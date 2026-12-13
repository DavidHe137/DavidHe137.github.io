"""Wok unit clips (animation track; SPEC §9, §16, §18, §20). Owner: claude/kitchen-animation-wok.

Station (all lengths in metres, Blender armature axes of the rat's root: +X = the rat's left,
-Y = forward, +Z = up). Numbers come from props.glb (prop_wok, stand_chef) and the places in
content/scene/animation/wok.json, so they are named here and exported in each clip's extras
(`wok`) for runtime use. If the props or the rat proportions move, edit the constants below
and rebuild; nothing else in this file hard-codes station geometry.

  chef on the crate (place wok_crate)   : wok centre CHEF_WOK ahead, wok origin WOK_Y below the feet
  taster on the crate's back half       : wok centre TASTER_WOK ahead
  wok: rim radius WOK_R, depth WOK_DEPTH, flat-bottom radius WOK_FB, inner surface
       z(d) = WOK_Y + WOK_T + WOK_DEPTH * ((d - WOK_FB) / (WOK_R - WOK_FB)) ** 1.7   (props_cook.build_wok)
  wooden spoon (dyn_spoon): grip origin, bowl SPOON_BOWL ahead along the tool axis

Clips
  chef     wok_oil, pour, wok_stir, wok_fold, slide_out, wok_sniff, chef_react
  taster   wok_tip (dish into the wok from the crate's back half), wok_tip_plate (eggs back in),
           wok_plate_catch (holds the plate by its near edge and catches the flicked eggs), taste_spoon
  seasoner pinch_take_cellar, pinch_take_jar, wok_pinch (the toss flourish)

Tool frames: spoon clips use the §16 dyn_* convention through director.PROP_AXES. Vessel clips
(dish, egg_bowl, plate) export the vessel's base frame as the tool: tool +Y = vessel up,
+Z = its front lip, origin at the base centre (the stand-in / food convention).

Run the audit (reach, contact and penetration report per clip) with
    blender -b --factory-startup -P tools/blender/anim_clips_wok.py -- --audit [--rig assets/models/rat.glb]
"""
import sys, os, math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim_common import *
import anim_lib as AL
from mathutils import Vector, Quaternion, Matrix

# ---------------------------------------------------------------------------------
# Station and reach constants (change here; §21)
# ---------------------------------------------------------------------------------
CHEF_WOK = 0.19      # chef root -> wok centre (horizontal)
TASTER_WOK = 0.21    # taster on the crate's back half -> wok centre
WOK_Y = -0.007       # wok origin (grate 0.955) relative to the crate top (0.962)
WOK_R = 0.14
WOK_DEPTH = 0.075
WOK_FB = 0.055
WOK_T = 0.0018
RIM_Z = WOK_Y + WOK_DEPTH + 0.0008
COUNTER_DROP = 0.042  # counter top below the crate top (taster/seasoner clips on the counter use 0)
SPOON_BOWL = 0.11     # dyn_spoon socket_bowl
SPOON_BACK = 0.036    # handle behind the grip
BOWL_CLEAR = 0.011    # spoon axis above the surface when the bowl's back touches it
DISH_R = 0.022        # the ramekin (oil, scallion whites); requested stand-in size (director's is 0.03)
EGG_BOWL_R = 0.027    # the pouring bowl the clip is authored for (see agent notes: prop scale)
PLATE_R = 0.06        # 'plate' stand-in

POUR_YAW = 40.0       # vessels pour off their front-LEFT lip: the high side then rises beside the
                      # right cheek instead of into the skull (the muzzle sits over the chest)
SHOULDER_Z = 0.095    # real rig (rat.glb): upper_arm head height
REACH = 0.044         # shoulder -> grip


def R3(f, l=0.0, z=0.0):
    """root-space point from (forward, left, up)"""
    return Vector((l, -f, z))


def wok_c(wok):
    return (wok, 0.0) if isinstance(wok, (int, float)) else tuple(wok)


def wok_r(f, l, wok=CHEF_WOK):
    cf, cl = wok_c(wok)
    return math.hypot(cf - f, cl - l)


def wok_z(f, l=0.0, wok=CHEF_WOK):
    """inner wok surface height under root-space (forward f, left l); wok = distance straight
    ahead, or the centre (forward, left) when the rat stands turned to the wok"""
    d = wok_r(f, l, wok) + 0.0022
    s = max(0.0, (d - WOK_FB) / (WOK_R - WOK_FB))
    return WOK_Y + WOK_T + WOK_DEPTH * min(s, 1.05) ** 1.7


def rim_f(l, wok=CHEF_WOK):
    """forward distance of the near rim at lateral offset l"""
    cf, cl = wok_c(wok)
    return cf - math.sqrt(max(WOK_R * WOK_R - (l - cl) ** 2, 0.0))


def tool_q(d, hint):
    F = AL.frame_from(Vector(d), Vector(hint))
    F0 = AL.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
    return (F @ F0.transposed()).to_quaternion()


def tool6(pos, q):
    e = q.to_euler("XYZ")
    return tuple(pos) + tuple(math.degrees(a) for a in e)


def spoon_tool(bowl, grip_guide, hint=(0, -0.6, 1.0), length=SPOON_BOWL):
    """tool tuple for a spoon whose bowl is at `bowl` and whose handle points at `grip_guide`"""
    B, G = Vector(bowl), Vector(grip_guide)
    d = (B - G).normalized()
    return tool6(B - d * length, tool_q(d, hint))


def vessel_q(tilt=0.0, yaw=0.0, roll=0.0):
    """vessel frame: up tipped `tilt` deg toward its front, front turned `yaw` deg to the left,
    rolled `roll` deg about the front axis (left side up)."""
    up, front = Vector((0, 0, 1)), Vector((0, -1, 0))
    qt = Quaternion(Vector((1, 0, 0)), math.radians(tilt))  # +X rotation tips up toward -Y (forward): front-down
    qr = Quaternion(Vector((0, -1, 0)), math.radians(roll))
    qy = Quaternion(Vector((0, 0, 1)), math.radians(yaw))
    q = qy @ qt @ qr
    return tool_q(q @ up, q @ front)


def vessel_point(tool, local):
    """root-space point of a vessel-local point (x left, y up, z front). The object frame of a
    tool is tq @ TOOL_F0, whose columns are the tool axes (+Y tip/vessel up, +Z spine/front)."""
    from mathutils import Euler

    q = Euler(tuple(math.radians(a) for a in tool[3:6]), "XYZ").to_quaternion()
    return Vector(tool[:3]) + (q @ AL.TOOL_F0) @ Vector(local)


def seg_keys(keys, N, loop=True):
    """[(frame, value, mode)] -> Curve (helper for vector paths)"""
    return Curve(keys, N if loop else None)


def lean_body(f, base, d):
    out = {}
    for k, v in base.items():
        dv = d.get(k, (0, 0, 0))
        out[k] = tuple(a + b for a, b in zip(v, dv))
    return out


def feet(c, keys):
    """keys: [(frame, rollL, rollR, mode)] with a fixed planted stance"""
    sL = (0.004, 0.003, 0, 11)
    sR = (-0.004, -0.002, 0, -13)
    c.key("foot.L", [(f, sL + (rl, -rl * 0.4), m) for f, rl, rr, m in keys])
    c.key("foot.R", [(f, sR + (rr, -rr * 0.4), m) for f, rl, rr, m in keys])


def wok_extras(c, wok=CHEF_WOK):
    c.extras["wok"] = dict(center=list(wok_c(wok)), y=WOK_Y, r=WOK_R, depth=WOK_DEPTH, rim=RIM_Z, flat=WOK_FB)


# =================================================================================
# wok_stir — gentle scramble, one-handed with the wooden spoon; the left hand braces on the
# near rim (the hand is the anchor the body pushes through). The pelvis leads every stroke:
# the hips drop and drive forward a few frames before the bowl moves, the chest follows, the
# head stays on the eggs. Two strokes per loop fan left then right across the near slope:
# dig in at the near wall, push slow and heavy across the flat bottom (effort: cheeks, weight
# onto the toes), lift off, and snap back on a quick arc above the curd.
# =================================================================================
CROUCH_W = CROUCH - 0.002


def _stir_common(c, N, strokes, body_amp=1.0, effort=0.35, lag_body=3.0):
    c.arm_mode = {"L": "ik", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=-90)}
    c.tool_side, c.tool_name = "R", "spoon"
    # left hand braced on the near rim, left of the spoon
    lb = 0.036
    brace = R3(rim_f(lb) - 0.004, lb, RIM_Z + 0.009)
    c.poses([(0, {"arm.L": W_of("L", brace), "hand.L": (24, -6, -78), "elbow.L": (1.0, 0.5, -0.1), "curl.L": (50, 58, 62, 68), "elbow.R": (-1.0, 0.4, -0.3)})])
    c.poses([(0, {"curl.R": (78, 84, 88, 90)})])
    wok_extras(c)


def clip_wok_stir():
    N = 44
    c = Clip("wok_stir", N)
    _stir_common(c, N, 2)
    # bowl path on the wok surface: (frame, forward, left, lift, mode)
    bk = [
        (0, 0.106, 0.004, 0.000, EASE), (5, 0.121, 0.012, 0.000, "auto"), (11, 0.145, 0.022, 0.000, EASE),
        (14, 0.143, 0.021, 0.007, FAST), (18, 0.124, 0.004, 0.015, "auto"),
        (22, 0.106, -0.006, 0.000, EASE), (27, 0.121, -0.014, 0.000, "auto"), (33, 0.138, -0.024, 0.000, EASE),
        (36, 0.136, -0.022, 0.007, FAST), (40, 0.123, -0.010, 0.015, "auto"),
    ]
    bow = Curve([(f, (fw, l, lift), m) for f, fw, l, lift, m in bk], N)
    gk = [
        (0, (0.040, -0.034, 0.087), EASE), (11, (0.057, -0.025, 0.075), EASE), (18, (0.044, -0.035, 0.089), "auto"),
        (22, (0.040, -0.039, 0.086), EASE), (33, (0.055, -0.045, 0.074), EASE), (40, (0.044, -0.039, 0.089), "auto"),
    ]
    gui = Curve(gk, N)

    def tool(fr):
        fw, l, lift = bow(fr)
        B = R3(fw, l, wok_z(fw, l) + BOWL_CLEAR + lift)
        gf, gl, gz = gui(fr)
        return spoon_tool(B, R3(gf, gl, gz))

    c.fn("tool", tool)
    # body: hips lead (keys ~3 frames ahead of the bowl), push = forward/down + toward the stroke side
    C = CROUCH_W
    base = {"hips": (18, 0, 0), "spine_01": (7, 0, 0), "spine_02": (6, 0, 0), "chest": (5, 0, 0), "neck": (-12, 0, 0), "head": (-20, 0, 0)}
    pushA = {"hips": (7, 3, 7), "spine_01": (2, 2, 3), "spine_02": (2, 2, 4), "chest": (3, 3, 9), "neck": (-3, -2, -5), "head": (-3, -2, -7)}
    pushB = {k: (v[0], -v[1], -v[2]) for k, v in pushA.items()}
    rel = {"hips": (-1, 0, 0), "chest": (-1, 0, 0), "head": (1, 0, 0)}
    c.poses([
        (41, dict(lean_body(0, base, {}), **{"hips.loc": (0.0, -0.0008, C)}), EASE),
        (8, dict(lean_body(0, base, pushA), **{"hips.loc": (0.0030, -0.0065, C - 0.0040)}), EASE),
        (14, dict(lean_body(0, base, rel), **{"hips.loc": (0.0005, -0.0004, C - 0.0006)}), "auto"),
        (19, dict(lean_body(0, base, {}), **{"hips.loc": (-0.0001, -0.0008, C)}), EASE),
        (30, dict(lean_body(0, base, pushB), **{"hips.loc": (-0.0030, -0.0065, C - 0.0040)}), EASE),
        (36, dict(lean_body(0, base, rel), **{"hips.loc": (-0.0005, -0.0004, C - 0.0006)}), "auto"),
    ])
    c.lags.update({"spine_01": 1, "spine_02": 1.5, "chest": 2.5, "neck": 3.5, "head": 4.5})
    feet(c, [(0, 0, 0, EASE), (9, 0, 5, EASE), (16, 0, 0, EASE), (22, 0, 0, EASE), (31, 5, 0, EASE), (38, 0, 0, EASE)])
    c.lags.update({"foot.L": 1, "foot.R": 1})
    c.poses([(0, {"tail": (-4, 10, 8, 16, 10, 26)}), (11, {"tail": (-2, -8, 10, -14, 12, -24)}, EASE), (22, {"tail": (-4, -10, 8, -16, 10, -26)}), (33, {"tail": (-2, 8, 10, 14, 12, 24)}, EASE)])
    c.tail_lag = 1.8
    c.poses([(0, {"ear_01.L": (-2, 0, 2), "ear_01.R": (-2, 0, -2)}), (11, {"ear_01.L": (6, 0, -2), "ear_01.R": (4, 0, 2)}), (22, {"ear_01.L": (-2, 0, 2), "ear_01.R": (-2, 0, -2)}), (33, {"ear_01.L": (4, 0, -2), "ear_01.R": (6, 0, 2)})])
    c.lags.update({"ear_01.L": 3, "ear_01.R": 4})
    c.poses([
        (0, {"face.smile": 0.3, "face.brow_down": 0.2, "face.cheek_puff": 0.0, "face.sniff": 0.0}),
        (9, {"face.cheek_puff": 0.35, "face.smile": 0.15, "face.brow_down": 0.35}, EASE),
        (16, {"face.cheek_puff": 0.0, "face.smile": 0.35, "face.brow_down": 0.15}),
        (20, {"face.sniff": 0.0}), (21, {"face.sniff": 0.7}, FAST), (23, {"face.sniff": 0.0}),
        (31, {"face.cheek_puff": 0.3, "face.smile": 0.15, "face.brow_down": 0.35}, EASE),
        (38, {"face.cheek_puff": 0.0, "face.smile": 0.3, "face.brow_down": 0.2}),
    ])
    c.events += [(3, "contact", {}), (25, "contact2", {})]
    return c


# =================================================================================
# Vessels held in both hands at the sides (dish, egg bowl). The clip keys the FRONT LIP and
# the tilt: a vessel tips about its lip, so the lip is what has to clear the wok rim and stay
# over the pour point; the base and the hands follow from it.
# =================================================================================
def vessel_tool_fn(lip, tilt, yaw, R, H, roll=None):
    def f(fr):
        q = vessel_q(tilt(fr), yaw(fr) if yaw else 0.0, roll(fr) if roll else 0.0)
        M = (q @ AL.TOOL_F0).to_matrix()
        base = Vector(R3(*lip(fr))) - M @ Vector((0, H, R))
        return tool6(base, q)

    return f


def vgrip(R, h, az_root, yaw, roll, inset=0.0025):
    """grip dict for a hand on a vessel's outer wall at height h, at azimuth az_root (deg from the
    rat's forward, + = left) when the vessel is yawed `yaw` deg. Offsets are tq-local
    (object-local (x, y, z) = tq-local (-x, -y, z))."""
    r = (math.sqrt(max(R * R - (R - h) ** 2, 0.0)) if h < R else R) + inset
    a = math.radians(az_root - yaw)
    ox, oz = r * math.sin(a), r * math.cos(a)
    return dict(offset=(-ox, -h, oz), roll=roll)


def vessel_grips(c, R, h, side_in=0.003):
    """hands on the outside of the wall at height h (vessel-local), palms in"""
    r = math.sqrt(max(R * R - (R - h) ** 2, 0.0)) if h < R else R
    x = r + side_in
    c.arm_mode = {"L": "grip", "R": "grip"}
    # grip offsets live in the tool's tq frame (object frame = tq @ TOOL_F0, a half turn about Z),
    # so object-local (x, y, z) is tq-local (-x, -y, z): the right hand (object -x) is tq +x
    c.grips = {"R": dict(offset=(x, -h, 0.0), roll=-90), "L": dict(offset=(-x, -h, 0.0), roll=90)}
    c.tool_side = "R"


LEAN0 = {"hips": (6, 0, 0), "spine_01": (3, 0, 0), "spine_02": (2, 0, 0), "chest": (1, 0, 0), "neck": (-4, 0, 0), "head": (-6, 0, 0)}


def body(dh=(0, 0, 0), ds=(0, 0, 0), dc=(0, 0, 0), dn=(0, 0, 0), dd=(0, 0, 0), loc=(0, 0, 0), base=LEAN0):
    out = {"hips": add(base["hips"], dh), "spine_01": add(base["spine_01"], ds), "spine_02": add(base["spine_02"], ds), "chest": add(base["chest"], dc), "neck": add(base["neck"], dn), "head": add(base["head"], dd)}
    out["hips.loc"] = (loc[0], loc[1], CROUCH + loc[2])
    return out


def clip_wok_oil():
    """Tip the ramekin of oil into the wok, one-handed from beside the right cheek (the muzzle
    sits right over anything held in front of the chest), the left hand braced on the rim. A
    breath and a small lift (anticipation); lean in and tip; draw a ribbon of oil along the near
    wall from left to right (a moving hold); a quick wrist flick upright cuts the drip
    (overshoot, settle); back to the chest with a pleased sniff at the warming oil."""
    N = 78
    c = Clip("wok_oil", N, loop=False)
    R, H = DISH_R, DISH_R * 0.95
    c.arm_mode = {"L": "ik", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    # right hand on the ramekin's right side near the top (object-local (-R, 0.7H, -0.004))
    c.grips = {"R": vgrip(R, 0.7 * H, -125, POUR_YAW, -90)}
    c.tool_side, c.tool_name = "R", "dish"
    lb = 0.036
    brace = R3(rim_f(lb) - 0.004, lb, RIM_Z + 0.009)
    lipk = [
        (0, (0.064, -0.026, 0.093), EASE), (8, (0.060, -0.028, 0.097), EASE), (18, (0.072, -0.022, 0.082), "auto"),
        (24, (0.075, -0.018, 0.076), EASE), (36, (0.077, -0.016, 0.074), "auto"), (48, (0.075, -0.024, 0.075), EASE),
        (53, (0.073, -0.026, 0.079), "auto"), (57, (0.067, -0.027, 0.090), FAST), (64, (0.066, -0.026, 0.093), "auto"), (78, (0.064, -0.026, 0.093), EASE),
    ]
    tk = [(0, 0, EASE), (8, -6, EASE), (18, 14, "auto"), (24, 38, "auto"), (28, 42, EASE), (48, 46, EASE), (53, 48, EASE), (57, -8, FAST), (61, 4, "auto"), (66, 0, EASE)]
    yk = [(0, POUR_YAW, EASE), (18, POUR_YAW + 8, "auto"), (36, POUR_YAW, "auto"), (52, POUR_YAW - 10, EASE), (66, POUR_YAW, EASE)]
    c.fn("tool", vessel_tool_fn(Curve(lipk), Curve(tk), Curve(yk), R, H))
    hipL = W_of("L", R3(0.020, 0.030, 0.064))
    near = W_of("L", brace + Vector((0, 0.002, 0.008)))
    c.poses([(0, {"arm.L": hipL, "hand.L": (10, 60, -40), "curl.L": (30, 40, 45, 50)}, EASE), (10, {"arm.L": hipL}, EASE), (16, {"arm.L": near, "hand.L": (24, -6, -78)}, "auto"),
             (19, {"arm.L": W_of("L", brace), "curl.L": (50, 58, 62, 68)}, HIT), (62, {"arm.L": W_of("L", brace)}, EASE), (66, {"arm.L": near}, "auto"), (74, {"arm.L": hipL, "hand.L": (10, 60, -40), "curl.L": (30, 40, 45, 50)}, EASE)])
    c.poses([(0, {"elbow.L": (1.0, 0.5, -0.1), "elbow.R": (-1.0, 0.2, -0.6)})])
    c.poses([(0, {"curl.R": (60, 66, 70, 74)}), (24, {"curl.R": (68, 72, 76, 80)}), (66, {"curl.R": (60, 66, 70, 74)})])
    hd = lambda d: add((-20, 8, 18), d)
    c.poses([
        (0, body((2, 0, -2), (0, 0, -1), (0, 0, -2), (-6, 0, 2), hd((0, 0, 0)), loc=(0, 0.000, 0)), EASE),
        (8, body((2, 0, -2), (0, 0, -1), (-3, 0, -2), (-5, 0, 2), hd((-4, 0, 0)), loc=(0, 0.0, 0.0008)), EASE),
        (15, body((6, 1, -3), (2, 0, -1), (1, 0, -3), (-8, 2, 4), hd((-6, 2, 4)), loc=(-0.0008, -0.0028, -0.0012))),
        (26, body((6, 1, -3), (2, 0, -1), (1, 0, -3), (-9, 2, 5), hd((-8, 2, 6)), loc=(-0.0008, -0.0028, -0.0014)), EASE),
        (40, body((6, 0, -4), (2, 0, -1), (1, 0, -4), (-9, 2, 5), hd((-9, 2, 8)), loc=(-0.0008, -0.0030, -0.0015)), "auto"),
        (52, body((6, -1, -5), (2, 0, -2), (1, 0, -4), (-9, 2, 4), hd((-9, 2, 4)), loc=(-0.0010, -0.0028, -0.0014)), EASE),
        (58, body((5, -1, -3), (1, 0, -1), (0, 0, -2), (-6, 1, 3), hd((-3, 0, 2)), loc=(-0.0006, -0.0024, -0.0010)), FAST),
        (64, body((4, 0, -3), (1, 0, -1), (0, 0, -2), (-6, 1, 2), hd((-5, 0, 2)), loc=(-0.0003, -0.0020, -0.0010)), "auto"),
        (72, body((1, 0, -2), (0, 0, -1), (-2, 0, -2), (-4, 0, 2), hd((0, -2, -4)), loc=(0, 0.0005, 0.0004)), EASE),
        (78, body((2, 0, -2), (0, 0, -1), (0, 0, -2), (-6, 0, 2), hd((0, 0, 0)), loc=(0, 0, 0)), EASE),
    ])
    c.lags.update({"head": 1.5, "neck": 1, "chest": 1})
    feet(c, [(0, 0, 0, EASE), (10, 0, 0, EASE), (20, 6, 6, "auto"), (52, 6, 7, EASE), (66, 0, 0, EASE)])
    c.poses([(0, {"tail": (-4, 6, 8, 10, 10, 20)}), (8, {"tail": (-8, 2, 6, 4, 6, 10)}), (24, {"tail": (8, -4, 14, -8, 14, -14)}, EASE), (50, {"tail": (8, 6, 14, 10, 14, 18)}, EASE), (60, {"tail": (2, -8, 10, -14, 10, -26)}, FAST), (78, {"tail": (-4, 6, 8, 10, 10, 20)}, EASE)])
    c.tail_lag = 2.0
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (8, {"ear_01.L": (-8, 0, 3), "ear_01.R": (-8, 0, -3)}), (24, {"ear_01.L": (8, 0, -2), "ear_01.R": (8, 0, 2)}, EASE), (58, {"ear_01.L": (-6, 0, 2), "ear_01.R": (-4, 0, -2)}, FAST), (70, {"ear_01.L": (2, 0, 0), "ear_01.R": (2, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 3})
    c.poses([
        (0, {"face.smile": 0.25, "face.brow_up": 0.1, "face.brow_down": 0.0, "face.mouth_open": 0.0, "face.sniff": 0.0, "face.blink_L": 0, "face.blink_R": 0}),
        (8, {"face.brow_up": 0.5, "face.mouth_open": 0.15}),
        (22, {"face.brow_up": 0.0, "face.brow_down": 0.35, "face.mouth_open": 0.0, "face.smile": 0.15}),
        (50, {"face.brow_down": 0.3}),
        (58, {"face.brow_down": 0.0, "face.brow_up": 0.4, "face.smile": 0.45}, FAST),
        (68, {"face.sniff": 0.0}), (70, {"face.sniff": 0.8}, FAST), (72, {"face.sniff": 0.2}), (74, {"face.sniff": 0.8}, FAST), (77, {"face.sniff": 0.0, "face.smile": 0.55, "face.brow_up": 0.2}),
    ])
    c.events += [(27, "contact", {}), (55, "drained", {})]
    c.extras["noBlink"] = [[20 / AL.FPS, 58 / AL.FPS]]
    wok_extras(c)
    return c




def clip_pour():
    """Pour the beaten egg, both hands, careful. The chef stands turned a little left of the wok
    so the bowl rides at his right front, under his chin and clear of the muzzle; he cocks his head
    left and peers down past his nose at the pour. Weight: a settle and a re-grip (the bowl is
    heavy for its size), lift over the rim with a small bob, a cautious test tilt (stop, look),
    then the committed pour, the tilt growing as the bowl empties (a moving hold while the egg
    ribbons onto the near slope), two shakes for the last of it, upright, and a breath."""
    N = 108
    c = Clip("pour", N, loop=False)
    R, H = EGG_BOWL_R, EGG_BOWL_R * 0.95
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    h = R * 0.55
    c.grips = {"L": vgrip(R, h, 128, POUR_YAW, 90), "R": vgrip(R, h, -132, POUR_YAW, -90)}
    c.tool_side, c.tool_name = "R", "egg_bowl"
    lipk = [
        (0, (0.066, -0.012, 0.096), EASE), (10, (0.065, -0.012, 0.093), EASE), (22, (0.077, -0.006, 0.092), "auto"),
        (30, (0.080, -0.005, 0.084), EASE), (40, (0.080, -0.005, 0.084), EASE), (50, (0.081, -0.004, 0.080), "auto"),
        (74, (0.082, -0.004, 0.073), EASE), (80, (0.082, -0.004, 0.075), FAST), (84, (0.082, -0.004, 0.072), FAST),
        (88, (0.082, -0.004, 0.075), FAST), (96, (0.072, -0.009, 0.094), "auto"), (108, (0.066, -0.012, 0.096), EASE),
    ]
    tk = [(0, 0, EASE), (10, -3, EASE), (22, 8, "auto"), (30, 26, EASE), (40, 26, EASE), (48, 40, "auto"), (74, 58, EASE), (80, 64, FAST), (84, 56, FAST), (88, 64, FAST), (94, 18, "auto"), (100, -4, "auto"), (108, 0, EASE)]
    yk = [(0, POUR_YAW, EASE), (108, POUR_YAW, EASE)]
    c.fn("tool", vessel_tool_fn(Curve(lipk), Curve(tk), Curve(yk), R, H))
    hd = lambda d: add((-26, 10, 18), d)
    nk = lambda d: add((-10, 6, 8), d)
    c.poses([
        (0, body((4, 0, -3), (1, 0, -2), (0, 0, -3), nk((0, 0, 0)), hd((0, 0, 0)), loc=(0, 0.0, -0.001)), EASE),
        (10, body((2, 0, -3), (0, 0, -2), (-2, 0, -3), nk((2, 0, 0)), hd((2, 0, 0)), loc=(0, 0.001, -0.004)), EASE),
        (22, body((8, 0, -4), (3, 0, -2), (2, 0, -4), nk((-2, 0, 0)), hd((-4, 0, 0)), loc=(-0.0006, -0.0030, -0.0005))),
        (30, body((9, 0, -4), (3, 0, -2), (2, 0, -4), nk((-2, 0, 0)), hd((-6, 0, 2)), loc=(-0.0008, -0.0036, -0.0022)), EASE),
        (40, body((9, 0, -4), (3, 0, -2), (2, 0, -4), nk((-2, 1, 0)), hd((-4, 3, 4)), loc=(-0.0008, -0.0036, -0.0021)), EASE),
        (52, body((10, 0, -5), (3, 0, -2), (2, 0, -5), nk((-3, 0, 0)), hd((-7, 0, 0)), loc=(-0.0008, -0.0040, -0.0026)), "auto"),
        (74, body((8, 0, -5), (2, 0, -2), (1, 0, -5), nk((-3, 0, 0)), hd((-9, 0, -2)), loc=(-0.0008, -0.0038, -0.0016)), EASE),
        (82, body((8, 0, -5), (2, 0, -2), (1, 0, -5), nk((-3, 0, 0)), hd((-7, 0, -2)), loc=(-0.0008, -0.0038, -0.0022)), FAST),
        (88, body((8, 0, -5), (2, 0, -2), (1, 0, -5), nk((-3, 0, 0)), hd((-9, 0, -2)), loc=(-0.0008, -0.0038, -0.0016)), FAST),
        (98, body((3, 0, -3), (1, 0, -2), (-3, 0, -3), nk((0, -2, -3)), hd((0, -4, -8)), loc=(0, 0.0006, 0.0006))),
        (108, body((4, 0, -3), (1, 0, -2), (0, 0, -3), nk((0, 0, 0)), hd((0, 0, 0)), loc=(0, 0.0, -0.001)), EASE),
    ])
    c.lags.update({"head": 1.5, "neck": 1, "chest": 1})
    feet(c, [(0, 0, 0, EASE), (10, 0, 0, EASE), (24, 5, 5, "auto"), (88, 6, 6, EASE), (98, 0, 0, EASE)])
    c.poses([(0, {"curl.L": (58, 62, 66, 70), "curl.R": (58, 62, 66, 70), "elbow.L": (1.0, 0.4, -0.6), "elbow.R": (-1.0, 0.4, -0.6)}), (8, {"curl.L": (40, 46, 50, 55), "curl.R": (40, 46, 50, 55)}, FAST), (12, {"curl.L": (64, 68, 72, 76), "curl.R": (64, 68, 72, 76)}, FAST), (100, {"curl.L": (58, 62, 66, 70), "curl.R": (58, 62, 66, 70)})])
    c.poses([(0, {"tail": (-4, 6, 8, 10, 10, 20)}), (10, {"tail": (-10, 0, 6, 0, 4, 6)}), (30, {"tail": (8, -6, 14, -10, 14, -16)}, EASE), (70, {"tail": (8, 8, 14, 12, 14, 20)}, EASE), (84, {"tail": (10, -6, 14, -10, 12, -22)}, FAST), (108, {"tail": (-4, 6, 8, 10, 10, 20)}, EASE)])
    c.tail_lag = 2.2
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (34, {"ear_01.L": (10, 0, -3), "ear_01.R": (6, 0, 3)}, EASE), (42, {"ear_01.L": (4, 0, -1), "ear_01.R": (10, 0, 3)}), (82, {"ear_01.L": (-6, 0, 2), "ear_01.R": (-4, 0, -2)}, FAST), (86, {"ear_01.L": (6, 0, -2), "ear_01.R": (6, 0, 2)}, FAST), (104, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 3})
    c.poses([
        (0, {"face.smile": 0.2, "face.brow_up": 0.0, "face.brow_down": 0.1, "face.mouth_open": 0.0, "face.cheek_puff": 0.0, "face.blink_L": 0, "face.blink_R": 0}),
        (10, {"face.cheek_puff": 0.4, "face.brow_down": 0.3}),
        (24, {"face.cheek_puff": 0.0, "face.brow_down": 0.45, "face.mouth_open": 0.1}),
        (34, {"face.brow_down": 0.1, "face.brow_up": 0.45, "face.mouth_open": 0.25}),
        (44, {"face.brow_up": 0.0, "face.brow_down": 0.35, "face.mouth_open": 0.0, "face.smile": 0.1}),
        (76, {"face.brow_down": 0.4, "face.cheek_puff": 0.2}),
        (90, {"face.cheek_puff": 0.0, "face.brow_down": 0.0, "face.brow_up": 0.4, "face.smile": 0.55}),
        (100, {"face.mouth_open": 0.3, "face.blink_L": 0.0, "face.blink_R": 0.0}), (104, {"face.mouth_open": 0.0, "face.blink_L": 0.7, "face.blink_R": 0.7, "face.smile": 0.65}), (108, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.brow_up": 0.15}),
    ])
    c.events += [(33, "contact", {}), (86, "drained", {})]
    c.extras["noBlink"] = [[24 / AL.FPS, 96 / AL.FPS]]
    wok_extras(c)
    return c


# =================================================================================
# wok_fold — the saucy fold: slower and heavier than the scramble (thick sauce). One big fold per
# loop: dig in at the near right, push under the sauce toward the centre-left (the effort), turn
# the spoon over to fold (a roll of the wrist, the bowl lifting through the sauce), press it down,
# drag back along the near wall, and a small pat. The pelvis drives each push; weight rocks.
# =================================================================================
def clip_wok_fold():
    N = 60
    c = Clip("wok_fold", N)
    _stir_common(c, N, 1)
    bk = [
        (0, 0.108, -0.020, 0.000, EASE), (10, 0.126, -0.006, 0.000, "auto"), (20, 0.146, 0.012, 0.000, EASE),
        (26, 0.144, 0.016, 0.012, "auto"), (31, 0.138, 0.010, 0.006, EASE), (34, 0.137, 0.008, 0.000, HIT), (40, 0.136, 0.007, 0.000, EASE),
        (46, 0.122, -0.002, 0.000, "auto"), (48, 0.110, -0.010, 0.000, EASE), (52, 0.112, -0.014, 0.006, "auto"), (55, 0.110, -0.018, 0.000, HIT),
    ]
    bow = Curve([(f, (fw, l, lift), m) for f, fw, l, lift, m in bk], N)
    gk = [(0, (0.040, -0.042, 0.086), EASE), (20, (0.058, -0.028, 0.074), EASE), (28, (0.052, -0.030, 0.086), "auto"), (36, (0.054, -0.032, 0.076), EASE), (48, (0.042, -0.040, 0.084), EASE)]
    gui = Curve(gk, N)
    rk = [(0, 0, EASE), (20, 10, EASE), (28, 100, "auto"), (36, 150, EASE), (44, 40, "auto"), (52, 0, EASE)]
    rol = Curve(rk, N)

    def tool(fr):
        fw, l, lift = bow(fr)
        B = R3(fw, l, wok_z(fw, l) + BOWL_CLEAR + lift)
        gf, gl, gz = gui(fr)
        G = R3(gf, gl, gz)
        d = (B - G).normalized()
        a = math.radians(rol(fr))
        up = Vector((0, -0.6, 1.0)).normalized()
        side = d.cross(up).normalized()
        hint = up * math.cos(a) + side * math.sin(a)
        return spoon_tool(B, G, hint)

    c.fn("tool", tool)
    C = CROUCH_W
    base = {"hips": (18, 0, 0), "spine_01": (7, 0, 0), "spine_02": (6, 0, 0), "chest": (5, 0, 0), "neck": (-12, 0, 0), "head": (-20, 0, 0)}
    push = {"hips": (5, 1.5, 4), "spine_01": (1, 1, 2), "spine_02": (1, 1, 2), "chest": (2, 1.5, 5), "neck": (-2, -1, -3), "head": (-2, -1, -4)}
    turn = {"hips": (2, 0.5, 2), "chest": (0, 0, 3), "head": (2, 0, -1)}
    back = {"hips": (-1, -1, -3), "chest": (-1, -1, -4), "head": (1, 1, 3)}
    c.poses([
        (56, dict(lean_body(0, base, back), **{"hips.loc": (-0.0010, -0.0004, C + 0.0004)}), EASE),
        (16, dict(lean_body(0, base, push), **{"hips.loc": (0.0016, -0.0058, C - 0.0034)}), EASE),
        (26, dict(lean_body(0, base, turn), **{"hips.loc": (0.0012, -0.0040, C - 0.0012)}), "auto"),
        (34, dict(lean_body(0, base, {"hips": (8, 1, 3), "spine_01": (3, 0, 1), "spine_02": (3, 0, 1), "chest": (4, 0, 3)}), **{"hips.loc": (0.0010, -0.0060, C - 0.0075)}), FAST),
        (40, dict(lean_body(0, base, {"hips": (8, 1, 3), "spine_01": (3, 0, 1), "spine_02": (3, 0, 1), "chest": (4, 0, 3)}), **{"hips.loc": (0.0010, -0.0058, C - 0.0070)}), EASE),
        (44, dict(lean_body(0, base, {}), **{"hips.loc": (-0.0004, -0.0020, C - 0.0008)}), "auto"),
    ])
    c.lags.update({"spine_01": 1, "spine_02": 2, "chest": 3, "neck": 4, "head": 5.5})
    feet(c, [(0, 4, 0, EASE), (16, 0, 7, EASE), (34, 0, 5, "auto"), (48, 3, 0, EASE)])
    c.lags.update({"foot.L": 1.5, "foot.R": 1.5})
    c.poses([(0, {"tail": (-4, -10, 8, -16, 10, -26)}), (18, {"tail": (-2, 10, 10, 16, 12, 28)}, EASE), (36, {"tail": (-4, 4, 8, 6, 10, 10)}), (48, {"tail": (-4, -8, 8, -14, 10, -24)}, EASE)])
    c.tail_lag = 2.2
    c.poses([(0, {"ear_01.L": (-2, 0, 2), "ear_01.R": (-2, 0, -2)}), (18, {"ear_01.L": (8, 0, -3), "ear_01.R": (6, 0, 3)}), (36, {"ear_01.L": (-4, 0, 2), "ear_01.R": (-2, 0, -2)}, FAST), (48, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)})])
    c.lags.update({"ear_01.L": 3, "ear_01.R": 4})
    c.poses([
        (0, {"face.smile": 0.35, "face.brow_down": 0.15, "face.cheek_puff": 0.0, "face.sniff": 0.0, "face.brow_up": 0.0}),
        (16, {"face.cheek_puff": 0.45, "face.smile": 0.1, "face.brow_down": 0.4}, EASE),
        (28, {"face.cheek_puff": 0.0, "face.smile": 0.4, "face.brow_down": 0.1, "face.brow_up": 0.2}),
        (36, {"face.cheek_puff": 0.2, "face.brow_up": 0.0}, FAST), (44, {"face.cheek_puff": 0.0, "face.smile": 0.45}),
        (50, {"face.sniff": 0.0}), (52, {"face.sniff": 0.7}, FAST), (54, {"face.sniff": 0.1}),
    ])
    c.events += [(4, "contact", {}), (36, "press", {})]
    return c


# =================================================================================
# slide_out — the curds are gathered with two pulls up the near-left wall, then one scoop and a
# flick over the left rim: the eggs fly onto the plate the taster holds behind his left shoulder
# (event 'release'; the director moves the egg object along an arc). Follow-through with the
# spoon high, a glance after the eggs, a proud settle.
# =================================================================================
SLIDE_RELEASE = 58


def clip_slide_out():
    N = 96
    c = Clip("slide_out", N, loop=False)
    _stir_common(c, N, 1)
    c.poses([(0, {"arm.L": W_of("L", R3(rim_f(0.036) - 0.004, 0.036, RIM_Z + 0.009))}, EASE), (44, {"arm.L": W_of("L", R3(rim_f(0.036) - 0.004, 0.036, RIM_Z + 0.009))}, EASE),
             (50, {"arm.L": W_of("L", R3(0.030, 0.034, 0.072)), "hand.L": (10, 50, -50)}, "auto"), (62, {"arm.L": W_of("L", R3(0.022, 0.032, 0.066))}, EASE), (96, {"arm.L": W_of("L", R3(0.022, 0.030, 0.064))}, EASE)])
    rel = SLIDE_RELEASE
    bk = [
        (0, 0.150, 0.010, 0.000, EASE), (10, 0.118, 0.024, 0.000, "auto"), (16, 0.104, 0.030, 0.004, EASE),
        (20, 0.122, 0.012, 0.012, FAST), (24, 0.148, 0.000, 0.000, EASE), (34, 0.116, 0.022, 0.000, "auto"), (40, 0.102, 0.032, 0.004, EASE),
        (46, 0.138, 0.010, 0.000, EASE), (52, 0.104, 0.034, 0.000, "auto"), (rel - 2, 0.090, 0.042, 0.008, FAST),
        (rel + 3, 0.096, 0.036, 0.016, FAST), (rel + 9, 0.098, 0.030, 0.022, EASE), (rel + 20, 0.098, 0.012, 0.012, "auto"), (rel + 28, 0.104, 0.004, 0.000, EASE), (N, 0.104, 0.004, 0.000, EASE),
    ]
    bow = Curve([(f, (fw, l, lift), m) for f, fw, l, lift, m in bk])
    gk = [(0, (0.050, -0.034, 0.074), EASE), (16, (0.040, -0.038, 0.082), EASE), (24, (0.052, -0.034, 0.072), EASE), (40, (0.040, -0.038, 0.082), EASE), (46, (0.050, -0.034, 0.074), EASE),
          (rel - 2, (0.036, -0.042, 0.084), FAST), (rel + 6, (0.032, -0.040, 0.086), "auto"), (rel + 20, (0.036, -0.040, 0.086), "auto"), (rel + 28, (0.038, -0.040, 0.085), EASE), (N, (0.038, -0.040, 0.085), EASE)]
    gui = Curve(gk)

    def tool(fr):
        fw, l, lift = bow(fr)
        B = R3(fw, l, wok_z(fw, l) + BOWL_CLEAR + lift)
        gf, gl, gz = gui(fr)
        return spoon_tool(B, R3(gf, gl, gz), hint=(0, 0.2, 1.0) if rel < fr < rel + 16 else (0, -0.6, 1.0))

    c.fn("tool", tool)
    C = CROUCH_W
    base = {"hips": (18, 0, 0), "spine_01": (7, 0, 0), "spine_02": (6, 0, 0), "chest": (5, 0, 0), "neck": (-12, 0, 0), "head": (-20, 0, 0)}
    reach = {"hips": (3, 0, -2), "chest": (1, 0, -3), "head": (-2, 0, 0)}
    pull = {"hips": (-2, 1, 4), "chest": (-1, 1, 6), "head": (1, 2, 6)}
    flick = {"hips": (-8, 2, -2), "spine_01": (-3, 1, -1), "spine_02": (-3, 1, -1), "chest": (-6, 2, -3), "neck": (2, 2, 10), "head": (4, 4, 16)}
    proud = {"hips": (-5, 0, 2), "spine_01": (-2, 0, 1), "spine_02": (-2, 0, 1), "chest": (-6, 0, 2), "neck": (2, 0, 0), "head": (-6, -4, -6)}
    c.poses([
        (0, dict(lean_body(0, base, reach), **{"hips.loc": (0.0, -0.004, C - 0.002)}), EASE),
        (14, dict(lean_body(0, base, pull), **{"hips.loc": (0.0008, 0.0, C)}), EASE),
        (22, dict(lean_body(0, base, reach), **{"hips.loc": (0.0, -0.004, C - 0.002)}), EASE),
        (38, dict(lean_body(0, base, pull), **{"hips.loc": (0.0008, 0.0, C)}), EASE),
        (45, dict(lean_body(0, base, reach), **{"hips.loc": (0.0, -0.0045, C - 0.003)}), EASE),
        (rel - 4, dict(lean_body(0, base, {"hips": (4, 0, -3), "chest": (2, 0, -4)}), **{"hips.loc": (-0.0006, -0.005, C - 0.0045)}), EASE),
        (rel + 2, dict(lean_body(0, base, flick), **{"hips.loc": (0.0012, 0.0015, C + 0.002)}), FAST),
        (rel + 9, dict(lean_body(0, base, flick), **{"hips.loc": (0.0014, 0.002, C + 0.0025)}), EASE),
        (rel + 24, dict(lean_body(0, base, proud), **{"hips.loc": (0.0, 0.003, C + 0.002)}), "auto"),
        (N, dict(lean_body(0, base, proud), **{"hips.loc": (0.0, 0.003, C + 0.0015)}), EASE),
    ])
    c.lags.update({"spine_01": 1, "spine_02": 1.5, "chest": 2, "neck": 3, "head": 4})
    feet(c, [(0, 0, 0, EASE), (rel - 4, 4, 4, EASE), (rel + 2, 0, 10, FAST), (rel + 14, 0, 6, EASE), (rel + 24, 0, 0, EASE)])
    c.poses([(0, {"tail": (-4, 6, 8, 10, 10, 20)}), (rel - 4, {"tail": (-2, -8, 10, -14, 12, -24)}, EASE), (rel + 4, {"tail": (14, 14, 18, 22, 16, 40)}, FAST), (rel + 20, {"tail": (4, 6, 12, 10, 12, 20)}, EASE), (N, {"tail": (-4, 6, 8, 10, 10, 20)}, EASE)])
    c.tail_lag = 2.0
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (rel - 4, {"ear_01.L": (6, 0, -2), "ear_01.R": (6, 0, 2)}), (rel + 3, {"ear_01.L": (-16, 0, 6), "ear_01.R": (-12, 0, -6)}, FAST), (rel + 16, {"ear_01.L": (4, 0, -2), "ear_01.R": (4, 0, 2)}), (N, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 3})
    c.poses([
        (0, {"face.smile": 0.3, "face.brow_down": 0.25, "face.brow_up": 0.0, "face.cheek_puff": 0.0, "face.mouth_open": 0.0, "face.blink_L": 0, "face.blink_R": 0}),
        (rel - 6, {"face.brow_down": 0.5, "face.cheek_puff": 0.4, "face.smile": 0.1}),
        (rel + 1, {"face.brow_down": 0.0, "face.brow_up": 0.7, "face.cheek_puff": 0.0, "face.mouth_open": 0.5, "face.smile": 0.4}, FAST),
        (rel + 16, {"face.mouth_open": 0.15, "face.smile": 0.7, "face.brow_up": 0.4}),
        (rel + 26, {"face.smile": 0.85, "face.blink_L": 0.0, "face.blink_R": 0.0}), (rel + 29, {"face.blink_L": 0.75, "face.blink_R": 0.75}, FAST), (rel + 33, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.brow_up": 0.15, "face.mouth_open": 0.0}),
    ])
    c.events += [(rel, "release", {}), (rel, "contact", {})]
    c.extras["noBlink"] = [[(rel - 8) / AL.FPS, (rel + 24) / AL.FPS]]
    return c


# =================================================================================
# wok_sniff — the spoon rests in the wok under a light right hand, the left braced on the rim. A
# small rise first (anticipation), then lean over the steam, four quick sniffs (nose, whiskers,
# sniff shape), a big inhale with the eyes squeezed shut, the savour (a slow sway, a smile that
# grows), sink back onto the heels with a satisfied breath.
# =================================================================================
def clip_wok_sniff():
    N = 84
    c = Clip("wok_sniff", N, loop=False)
    _stir_common(c, N, 1)
    B0 = R3(0.118, 0.004, wok_z(0.118, 0.004) + BOWL_CLEAR)
    c.fn("tool", lambda fr: spoon_tool(B0, R3(0.036, -0.040, 0.085)))
    c.poses([(0, {"curl.R": (55, 60, 66, 72)}), (30, {"curl.R": (50, 55, 60, 66)}), (84, {"curl.R": (55, 60, 66, 72)})])
    C = CROUCH_W
    base = {"hips": (12, 0, 0), "spine_01": (4, 0, 0), "spine_02": (3, 0, 0), "chest": (3, 0, 0), "neck": (-12, 0, 0), "head": (-18, 0, 0)}
    c.poses([
        (0, dict(base, **{"hips.loc": (0, -0.001, C)}), EASE),
        (8, dict(lean_body(0, base, {"hips": (-1, 0, 0), "chest": (-4, 0, 0), "neck": (2, 0, 0), "head": (-6, 0, 3)}), **{"hips.loc": (0, 0.0, C + 0.002)}), EASE),
        (18, dict(lean_body(0, base, {"hips": (3, 2, 4), "spine_01": (3, 1, 2), "spine_02": (2, 1, 2), "chest": (2, 1, 3), "neck": (0, 0, 2), "head": (-2, 6, 6)}), **{"hips.loc": (0.0012, -0.0045, C + 0.001)})),
        (21, {"neck": (-13, 0, 2), "head": (-20, 6, 6)}, EASE), (22.5, {"neck": (-11, 0, 2), "head": (-21, 6, 6)}, FAST), (24, {"neck": (-13, 0, 2), "head": (-19, 6, 6)}),
        (26, {"neck": (-11, 0, 2), "head": (-21, 5, 5)}, FAST), (27.5, {"neck": (-13, 0, 2), "head": (-19, 5, 5)}),
        (29.5, {"neck": (-10.5, 0, 2), "head": (-20, 4, 4)}, FAST), (31, {"neck": (-13, 0, 2), "head": (-18, 4, 4)}),
        (33, {"neck": (-10, 0, 2), "head": (-19, 4, 4)}, FAST),
        (42, dict(lean_body(0, base, {"hips": (4, 2, 2), "spine_01": (1, 1, 1), "spine_02": (0, 1, 1), "chest": (-6, 2, 2), "neck": (-2, 0, 0), "head": (-22, 8, 2)}), **{"hips.loc": (0.001, -0.002, C + 0.0035)}), EASE),
        (52, {"head": (-24, 9, -2), "chest": (-7, 2, 1)}, EASE),
        (60, {"head": (-22, 4, 4), "chest": (-6, 1, 3)}, EASE),
        (68, dict(base, **{"hips.loc": (0, 0.0025, C - 0.002)}), "auto"),
        (74, {"hips.loc": (0, 0.001, C - 0.0005)}, EASE),
        (84, dict(base, **{"hips.loc": (0, -0.001, C)}), EASE),
    ])
    c.lags.update({"head": 0.8, "chest": 1.2, "spine_02": 1.5})
    feet(c, [(0, 0, 0, EASE), (8, 0, 0, EASE), (18, 12, 11, "auto"), (52, 12, 11, EASE), (66, 0, 0, FAST), (70, -6, -6, "auto"), (76, 0, 0, EASE)])
    w0 = {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}
    tw = lambda a: {"whiskers.L": (-a, 0, a * 0.6), "whiskers.R": (-a, 0, -a * 0.6), "nose": (-a * 0.8, 0, 0)}
    c.poses([(0, w0, EASE), (21, w0), (22.5, tw(14), FAST), (24, w0), (26, tw(12), FAST), (27.5, w0), (29.5, tw(16), FAST), (31, w0), (33, tw(14), FAST), (35, w0), (42, tw(6)), (48, tw(9)), (56, w0, EASE)])
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE), (16, {"ear_01.L": (16, 0, -6), "ear_01.R": (0, 0, 0)}), (18, {"ear_01.R": (16, 0, 6)}), (42, {"ear_01.L": (8, 0, -2), "ear_01.R": (11, 0, 2)}), (66, {"ear_01.L": (-6, 0, 3), "ear_01.R": (-3, 0, -2)}), (80, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 2})
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (18, {"tail": (6, -4, 16, -6, 14, -10)}), (42, {"tail": (8, 6, 18, 10, 16, 24)}, EASE), (66, {"tail": (-10, -6, 8, -12, 6, -16)}), (84, {"tail": (-6, 6, 10, 10, 10, 20)})])
    c.tail_lag = 2.2
    c.poses([
        (0, {"face.sniff": 0.0, "face.smile": 0.25, "face.blink_L": 0.0, "face.blink_R": 0.0, "face.brow_up": 0.1, "face.mouth_open": 0.0}),
        (18, {"face.sniff": 0.2, "face.brow_up": 0.5}),
        (22.5, {"face.sniff": 1.0}, FAST), (24, {"face.sniff": 0.3}), (26, {"face.sniff": 1.0}, FAST), (27.5, {"face.sniff": 0.3}),
        (29.5, {"face.sniff": 1.0}, FAST), (31, {"face.sniff": 0.3}), (33, {"face.sniff": 1.0}, FAST),
        (36, {"face.sniff": 0.5, "face.blink_L": 0.1, "face.blink_R": 0.1}),
        (42, {"face.sniff": 0.6, "face.blink_L": 0.85, "face.blink_R": 0.8, "face.smile": 0.4}),
        (54, {"face.sniff": 0.0, "face.blink_L": 0.8, "face.blink_R": 0.75, "face.smile": 0.95, "face.brow_up": 0.6}),
        (60, {"face.smile": 1.0, "face.brow_up": 0.7}),
        (68, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.7, "face.brow_up": 0.2, "face.mouth_open": 0.25}), (74, {"face.mouth_open": 0.0}),
    ])
    c.extras["noBlink"] = [[34 / AL.FPS, 70 / AL.FPS]]
    c.events += [(42, "inhale", {})]
    return c


# =================================================================================
# chef_react — paired with taste_spoon (same length and beats, started together). The chef holds
# the spoon upright at his chest like a sceptre and watches the taster (the director's look-at
# turns the head). Hopeful lean while the taster dips and blows; at the taste he freezes and holds
# his breath (cheeks puffed, ears forward, up on his toes); at the verdict (TASTE_VERDICT) a burst
# of pride: chest out, the spoon lifts, a big smile and a bounce, then a modest "of course" nod.
# =================================================================================
TASTE_N = 132
TASTE_IN = 62       # spoon at the lips
TASTE_VERDICT = 92  # the eyes pop


def clip_chef_react():
    N = TASTE_N
    v = TASTE_VERDICT
    c = Clip("chef_react", N, loop=False)
    c.arm_mode = {"L": "ik", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=-90)}
    c.tool_side, c.tool_name = "R", "spoon"
    sk = [(0, (0.030, -0.030, 0.074), EASE), (40, (0.032, -0.028, 0.076), EASE), (TASTE_IN, (0.030, -0.026, 0.080), EASE), (v - 2, (0.030, -0.026, 0.081), EASE),
          (v + 3, (0.030, -0.028, 0.076), FAST), (v + 9, (0.034, -0.034, 0.096), FAST), (v + 14, (0.032, -0.034, 0.097), EASE), (v + 30, (0.030, -0.030, 0.086), EASE), (N, (0.030, -0.030, 0.076), EASE)]
    grip = Curve(sk)
    tilt = Curve([(0, 10, EASE), (v - 2, 6, EASE), (v + 6, -12, FAST), (v + 14, -6, EASE), (N, 10, EASE)])

    def tool(fr):
        G = R3(*grip(fr))
        a = math.radians(tilt(fr))
        d = Vector((-0.35, -math.sin(a), math.cos(a))).normalized()  # bowl up, leaning out to his right, away from the head
        return tool6(G, tool_q(d, (0, -1, 0)))

    c.fn("tool", tool)
    hipL = W_of("L", R3(0.016, 0.028, 0.066))
    c.poses([(0, {"arm.L": hipL, "hand.L": (10, 60, -40), "curl.L": (30, 40, 45, 50), "elbow.L": (1, 0.4, -0.6), "elbow.R": (-1, 0.2, -0.8), "curl.R": (76, 82, 86, 90)}, EASE),
             (TASTE_IN, {"arm.L": W_of("L", R3(0.022, 0.026, 0.074)), "curl.L": (60, 66, 70, 76)}, EASE), (v - 2, {"arm.L": W_of("L", R3(0.022, 0.026, 0.075))}, EASE),
             (v + 6, {"arm.L": W_of("L", R3(0.012, 0.040, 0.070)), "curl.L": (10, 15, 20, 25), "hand.L": (0, 30, -20)}, FAST), (v + 24, {"arm.L": hipL, "hand.L": (10, 60, -40), "curl.L": (30, 40, 45, 50)}, EASE)])
    C = CROUCH
    up = {"hips": (2, 0, 0), "spine_01": (1, 0, 0), "spine_02": (0, 0, 0), "chest": (0, 0, 0), "neck": (-2, 0, 0), "head": (-2, 0, 0)}
    hope = {"hips": (8, 3, 6), "spine_01": (4, 2, 3), "spine_02": (3, 2, 3), "chest": (3, 2, 5), "neck": (-2, 3, 3), "head": (2, 10, 6)}
    hold = {"hips": (4, 1, 3), "spine_01": (2, 1, 2), "spine_02": (1, 0, 2), "chest": (-1, 0, 2), "neck": (-3, 1, 1), "head": (-2, 4, 2)}
    pride = {"hips": (-8, 0, 0), "spine_01": (-4, 0, 0), "spine_02": (-4, 0, 0), "chest": (-12, 0, 0), "neck": (2, 0, 0), "head": (-12, -6, -3)}
    nod1 = dict(pride, head=(4, -2, -2), neck=(4, 0, 0))
    c.poses([
        (0, dict(up, **{"hips.loc": (0, 0, C)}), EASE),
        (24, dict(hope, **{"hips.loc": (0.0008, -0.002, C - 0.001)}), EASE),
        (44, dict(lean_body(0, hope, {"head": (2, 2, 0)}), **{"hips.loc": (0.0009, -0.0024, C - 0.0012)}), EASE),
        (TASTE_IN - 2, dict(hold, **{"hips.loc": (0.0004, -0.001, C + 0.002)}), "auto"),
        (TASTE_IN + 6, dict(lean_body(0, hold, {"chest": (-1, 0, 0)}), **{"hips.loc": (0.0004, -0.0012, C + 0.0028)}), EASE),
        (v - 2, dict(lean_body(0, hold, {"chest": (-2, 0, 0), "head": (1, 0, 0)}), **{"hips.loc": (0.0004, -0.0012, C + 0.003)}), EASE),
        (v + 3, dict(lean_body(0, hold, {"hips": (4, 0, 0), "chest": (4, 0, 0), "head": (6, 0, 0)}), **{"hips.loc": (0.0, 0.001, C - 0.007)}), FAST),
        (v + 9, dict(pride, **{"hips.loc": (0, 0.002, C + 0.005)}), FAST),
        (v + 14, dict(pride, **{"hips.loc": (0, 0.002, C + 0.0)}), "auto"),
        (v + 22, dict(nod1, **{"hips.loc": (0, 0.0015, C + 0.001)}), "auto"),
        (v + 28, dict(pride, **{"hips.loc": (0, 0.0015, C + 0.001)}), "auto"),
        (N, dict(up, **{"hips.loc": (0, 0, C)}), EASE),
    ])
    c.lags.update({"head": 1.5, "neck": 1, "chest": 1})
    feet(c, [(0, 0, 0, EASE), (TASTE_IN - 2, 0, 0, EASE), (TASTE_IN + 6, 10, 10, "auto"), (v - 2, 11, 11, EASE), (v + 3, -2, -2, FAST), (v + 9, 14, 14, FAST), (v + 14, 4, 4, "auto"), (v + 18, 0, 0, EASE)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (40, {"tail": (-4, -6, 10, -10, 10, -20)}, EASE), (TASTE_IN, {"tail": (4, 2, 14, 4, 14, 8)}), (v - 2, {"tail": (6, 2, 16, 4, 16, 10)}, EASE),
             (v + 6, {"tail": (10, 16, 18, 26, 18, 50)}, FAST), (v + 18, {"tail": (2, -10, 12, -16, 12, -30)}), (N, {"tail": (-6, 6, 10, 10, 10, 20)}, EASE)])
    c.tail_lag = 2.0
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (TASTE_IN, {"ear_01.L": (14, 0, -4), "ear_01.R": (14, 0, 4)}, EASE), (v - 2, {"ear_01.L": (16, 0, -4), "ear_01.R": (16, 0, 4)}, EASE),
             (v + 4, {"ear_01.L": (-14, 0, 6), "ear_01.R": (-12, 0, -6)}, FAST), (v + 16, {"ear_01.L": (4, 0, -2), "ear_01.R": (4, 0, 2)}), (N, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 3})
    c.poses([
        (0, {"face.smile": 0.3, "face.brow_up": 0.2, "face.cheek_puff": 0.0, "face.mouth_open": 0.0, "face.blink_L": 0, "face.blink_R": 0, "face.brow_down": 0.0}),
        (24, {"face.brow_up": 0.6, "face.smile": 0.35}),
        (TASTE_IN - 2, {"face.brow_up": 0.7, "face.cheek_puff": 0.0, "face.smile": 0.2}),
        (TASTE_IN + 6, {"face.cheek_puff": 0.7, "face.smile": 0.0, "face.brow_up": 0.8}),
        (v - 2, {"face.cheek_puff": 0.8, "face.brow_up": 0.9}),
        (v + 3, {"face.cheek_puff": 0.0, "face.mouth_open": 0.6, "face.smile": 0.7, "face.brow_up": 1.0}, FAST),
        (v + 14, {"face.mouth_open": 0.2, "face.smile": 1.0, "face.brow_up": 0.5}),
        (v + 21, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (v + 24, {"face.blink_L": 0.85, "face.blink_R": 0.85, "face.mouth_open": 0.0}, FAST), (v + 28, {"face.blink_L": 0.0, "face.blink_R": 0.0}),
        (N, {"face.smile": 0.55, "face.brow_up": 0.2}),
    ])
    c.extras["noBlink"] = [[(TASTE_IN - 4) / AL.FPS, (v + 18) / AL.FPS]]
    c.events += [(v, "verdict", {})]
    wok_extras(c)
    return c


# =================================================================================
# taste_spoon — the taster on the crate's back half (wok TASTER_WOK ahead). Lean in, dip the
# wooden spoon into the sauce at the near slope, lift it out over the rim; the left hand comes up
# under the bowl to catch drips while the right hand slides up the handle (grip.R) so the bowl can
# reach the mouth; two blows (cheeks, a pursed mouth), a careful taste, chew with the eyes shut
# (the suspense the chef watches), then the verdict: eyes pop, ears flick, a bounce on the toes,
# a happy wiggle; the spoon goes down to the side and he turns to the chef with a nod.
# =================================================================================
def clip_taste_spoon():
    N = TASTE_N
    v, tin = TASTE_VERDICT, TASTE_IN
    W = TASTER_WOK
    c = Clip("taste_spoon", N, loop=False)
    c.arm_mode = {"L": "ik", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=-90)}
    c.tool_side, c.tool_name = "R", "spoon"
    dip = (0.128, 0.004)
    mouth = (0.068, -0.014, 0.100)
    # bowl path (root space) and the hand's slide along the handle (tq-local y, negative = toward the bowl)
    bk = [
        (0, (0.062, -0.100, 0.034), EASE), (10, (0.090, -0.040, 0.082), "auto"), (16, (0.118, 0.0, wok_z(*dip, W) + 0.030), "auto"),
        (22, (dip[0], dip[1], wok_z(*dip, W) + BOWL_CLEAR + 0.004), EASE), (26, (dip[0] - 0.004, dip[1], wok_z(*dip, W) + BOWL_CLEAR + 0.003), "auto"),
        (32, (0.104, -0.002, 0.064), "auto"), (38, (0.084, -0.008, 0.090), "auto"), (46, (0.078, -0.012, 0.100), EASE),
        (56, (0.078, -0.012, 0.100), EASE), (tin, mouth, EASE), (tin + 8, mouth, EASE), (tin + 14, (0.078, -0.016, 0.096), "auto"),
        (v - 2, (0.076, -0.018, 0.094), EASE), (v + 10, (0.066, -0.080, 0.060), "auto"), (N, (0.062, -0.100, 0.034), EASE),
    ]
    bow = Curve(bk)
    gk = [(0, (0.022, -0.064, 0.070)), (22, (0.050, -0.030, 0.090)), (32, (0.040, -0.034, 0.090)), (46, (0.024, -0.050, 0.080)), (tin, (0.026, -0.050, 0.082)), (v + 10, (0.022, -0.060, 0.070)), (N, (0.022, -0.064, 0.070))]
    gui = Curve([(f, g, EASE) for f, g in gk])
    slide = Curve([(0, 0.0, EASE), (34, 0.0, EASE), (44, 0.045, EASE), (v + 8, 0.045, EASE), (v + 20, 0.0, EASE)])
    c.fn("grip.R", lambda fr: (0, -slide(fr), 0))

    def tool(fr):
        B = R3(*bow(fr))
        G = R3(*gui(fr))
        d = (B - G).normalized()
        hint = (0, -0.3, 1.0)
        # grip offset: the hand sits `slide` up the handle; tool origin stays SPOON_BOWL behind the bowl
        return spoon_tool(B, G, hint)

    c.fn("tool", tool)
    under = lambda fr: None
    c.poses([(0, {"arm.L": W_of("L", R3(0.016, 0.028, 0.064)), "hand.L": (10, 60, -40), "curl.L": (30, 40, 45, 50), "elbow.L": (1, 0.4, -0.6), "elbow.R": (-1, 0.3, -0.6), "curl.R": (72, 78, 84, 88)}, EASE),
             (30, {"arm.L": W_of("L", R3(0.020, 0.026, 0.066))}, EASE), (40, {"arm.L": W_of("L", R3(0.046, 0.000, 0.080)), "hand.L": (-70, 0, -90), "curl.L": (30, 35, 40, 45)}, "auto"),
             (48, {"arm.L": W_of("L", R3(0.048, -0.002, 0.084))}, EASE), (tin, {"arm.L": W_of("L", R3(0.046, -0.002, 0.088))}, EASE), (tin + 12, {"arm.L": W_of("L", R3(0.042, 0.000, 0.082))}, EASE),
             (v - 4, {"arm.L": W_of("L", R3(0.030, 0.020, 0.074)), "hand.L": (0, 40, -60), "curl.L": (40, 50, 55, 60)}, EASE), (v + 4, {"arm.L": W_of("L", R3(0.016, 0.040, 0.090)), "curl.L": (5, 10, 15, 20), "hand.L": (-20, 20, -20)}, FAST),
             (v + 24, {"arm.L": W_of("L", R3(0.016, 0.028, 0.064)), "hand.L": (10, 60, -40), "curl.L": (30, 40, 45, 50)}, EASE)])
    C = CROUCH
    up = {"hips": (2, 0, 0), "spine_01": (1, 0, 0), "spine_02": (0, 0, 0), "chest": (0, 0, 0), "neck": (-2, 0, 0), "head": (-2, 0, 0)}
    lean = {"hips": (16, 0, -2), "spine_01": (6, 0, -1), "spine_02": (5, 0, -1), "chest": (4, 0, -2), "neck": (-6, 0, 0), "head": (-6, 0, 0)}
    look = {"hips": (6, 0, -3), "spine_01": (2, 0, -1), "spine_02": (1, 0, -1), "chest": (0, 0, -3), "neck": (-2, 0, -2), "head": (8, -4, -8)}
    blow = dict(look, head=(10, -4, -10), neck=(0, 0, -2))
    taste = dict(look, head=(14, -2, -12), neck=(2, 0, -3))
    chew = dict(look, head=(-4, 2, -6), neck=(-4, 0, -2), chest=(-3, 0, -2))
    pop = {"hips": (-4, 0, 0), "spine_01": (-2, 0, 0), "spine_02": (-2, 0, 0), "chest": (-6, 0, 0), "neck": (4, 0, 0), "head": (-12, 0, 6)}
    turn = {"hips": (0, 0, 8), "spine_01": (0, 0, 4), "spine_02": (0, 0, 4), "chest": (-2, 0, 8), "neck": (0, 0, 6), "head": (-2, -4, 12)}
    c.poses([
        (0, dict(up, **{"hips.loc": (0, 0, C)}), EASE),
        (8, dict(lean_body(0, up, {"hips": (-3, 0, 0), "head": (3, 0, 0)}), **{"hips.loc": (0, 0.0015, C + 0.001)}), EASE),
        (22, dict(lean, **{"hips.loc": (0.0, -0.0055, C - 0.003)}), "auto"),
        (26, dict(lean, **{"hips.loc": (0.0, -0.0050, C - 0.0035)}), EASE),
        (38, dict(look, **{"hips.loc": (0.0, -0.001, C)}), "auto"),
        (46, dict(blow, **{"hips.loc": (0.0, -0.001, C)}), EASE), (50, dict(lean_body(0, blow, {"head": (-2, 0, 0)}), **{"hips.loc": (0.0, -0.0008, C)}), "auto"), (54, dict(blow, **{"hips.loc": (0.0, -0.001, C)}), "auto"),
        (tin, dict(taste, **{"hips.loc": (0.0, -0.0015, C - 0.0005)}), EASE), (tin + 8, dict(taste, **{"hips.loc": (0.0, -0.0015, C - 0.0005)}), EASE),
        (tin + 16, dict(chew, **{"hips.loc": (0.0, 0.0005, C)}), "auto"),
        (tin + 21, dict(lean_body(0, chew, {"head": (3, -2, 2)}), **{"hips.loc": (0.0, 0.0005, C - 0.0005)}), "auto"),
        (tin + 26, dict(lean_body(0, chew, {"head": (-1, 2, -1)}), **{"hips.loc": (0.0, 0.0005, C)}), "auto"),
        (v - 2, dict(lean_body(0, chew, {"head": (2, 0, 0)}), **{"hips.loc": (0.0, 0.0005, C - 0.001)}), EASE),
        (v + 3, dict(pop, **{"hips.loc": (0.0, 0.002, C + 0.004)}), FAST),
        (v + 8, dict(pop, **{"hips.loc": (0.0, 0.002, C - 0.002)}), FAST),
        (v + 13, dict(lean_body(0, pop, {"hips": (0, 3, 0), "chest": (0, 4, 0), "head": (0, -6, 0)}), **{"hips.loc": (0.001, 0.002, C + 0.003)}), "auto"),
        (v + 18, dict(lean_body(0, pop, {"hips": (0, -3, 0), "chest": (0, -4, 0), "head": (0, 6, 0)}), **{"hips.loc": (-0.001, 0.002, C + 0.0)}), "auto"),
        (v + 28, dict(turn, **{"hips.loc": (0.0, 0.001, C)}), EASE),
        (v + 32, dict(lean_body(0, turn, {"head": (8, 0, 0), "neck": (4, 0, 0)}), **{"hips.loc": (0.0, 0.001, C)}), "auto"),
        (v + 36, dict(turn, **{"hips.loc": (0.0, 0.001, C)}), "auto"),
        (N, dict(up, **{"hips.loc": (0, 0, C)}), EASE),
    ])
    c.lags.update({"head": 1.2, "neck": 0.8, "chest": 1})
    feet(c, [(0, 0, 0, EASE), (8, 0, 0, EASE), (22, 10, 9, "auto"), (28, 10, 9, EASE), (38, 0, 0, EASE), (v - 2, 0, 0, EASE), (v + 3, 14, 14, FAST), (v + 8, -6, -6, FAST), (v + 13, 8, 0, "auto"), (v + 18, 0, 8, "auto"), (v + 26, 0, 0, EASE)])
    c.poses([(0, {"jaw": (0, 0, 0)}), (tin - 2, {"jaw": (6, 0, 0)}, EASE), (tin + 6, {"jaw": (2, 0, 0)}), (tin + 14, {"jaw": (0, 0, 0)}), (tin + 17, {"jaw": (7, 0, 0)}), (tin + 20, {"jaw": (1, 0, 0)}), (tin + 23, {"jaw": (6, 0, 0)}), (tin + 26, {"jaw": (0, 0, 0)}), (v + 3, {"jaw": (8, 0, 0)}, FAST), (v + 14, {"jaw": (2, 0, 0)}), (N, {"jaw": (0, 0, 0)})])
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (22, {"ear_01.L": (8, 0, -2), "ear_01.R": (8, 0, 2)}), (tin + 16, {"ear_01.L": (-4, 0, 2), "ear_01.R": (-4, 0, -2)}, EASE), (v - 2, {"ear_01.L": (-6, 0, 2), "ear_01.R": (-6, 0, -2)}, EASE),
             (v + 3, {"ear_01.L": (22, 0, -8), "ear_01.R": (22, 0, 8)}, FAST), (v + 9, {"ear_01.L": (-10, 0, 4), "ear_01.R": (-8, 0, -4)}, FAST), (v + 18, {"ear_01.L": (6, 0, -2), "ear_01.R": (6, 0, 2)}), (N, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.5})
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (22, {"tail": (8, -4, 16, -6, 14, -10)}), (tin, {"tail": (-2, 4, 10, 6, 10, 10)}, EASE), (v - 2, {"tail": (-4, 2, 10, 4, 10, 8)}, EASE),
             (v + 4, {"tail": (14, 16, 20, 28, 18, 50)}, FAST), (v + 13, {"tail": (8, -16, 16, -26, 16, -46)}, "auto"), (v + 20, {"tail": (8, 14, 16, 22, 16, 40)}, "auto"), (N, {"tail": (-6, 6, 10, 10, 10, 20)}, EASE)])
    c.tail_lag = 1.8
    c.poses([
        (0, {"face.smile": 0.25, "face.brow_up": 0.1, "face.mouth_open": 0.0, "face.cheek_puff": 0.0, "face.blink_L": 0, "face.blink_R": 0, "face.brow_down": 0.0, "face.sniff": 0.0}),
        (20, {"face.brow_down": 0.3, "face.smile": 0.1}),
        (38, {"face.brow_down": 0.0, "face.brow_up": 0.3, "face.sniff": 0.0}), (40, {"face.sniff": 0.8}, FAST), (42, {"face.sniff": 0.0}),
        (45, {"face.cheek_puff": 0.0, "face.mouth_open": 0.05}), (47, {"face.cheek_puff": 0.8, "face.mouth_open": 0.12}, FAST), (50, {"face.cheek_puff": 0.1, "face.mouth_open": 0.08}),
        (52, {"face.cheek_puff": 0.85, "face.mouth_open": 0.12}, FAST), (55, {"face.cheek_puff": 0.0, "face.mouth_open": 0.05}),
        (tin - 2, {"face.mouth_open": 0.55, "face.brow_up": 0.4}), (tin + 6, {"face.mouth_open": 0.1}),
        (tin + 12, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.15}), (tin + 16, {"face.blink_L": 0.9, "face.blink_R": 0.9, "face.brow_up": 0.0, "face.brow_down": 0.2}),
        (v - 2, {"face.blink_L": 0.92, "face.blink_R": 0.92, "face.smile": 0.35, "face.brow_down": 0.1}),
        (v + 2, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.brow_up": 1.0, "face.brow_down": 0.0, "face.smile": 0.9, "face.mouth_open": 0.55}, FAST),
        (v + 14, {"face.mouth_open": 0.2, "face.smile": 1.0, "face.brow_up": 0.7}),
        (v + 30, {"face.smile": 0.8, "face.brow_up": 0.3, "face.mouth_open": 0.0}), (N, {"face.smile": 0.5, "face.brow_up": 0.15}),
    ])
    c.events += [(22, "dip", {}), (24, "contact", {}), (tin, "taste", {}), (v, "verdict", {})]
    c.extras["noBlink"] = [[30 / AL.FPS, (v + 10) / AL.FPS]]
    wok_extras(c, W)
    return c


# =================================================================================
# taster vessel clips on the crate's back half: wok_tip (dish of scallion whites) and
# wok_tip_plate (slides the scrambled eggs back in off the plate, held by its near edge)
# =================================================================================
def clip_wok_tip():
    c = clip_wok_oil()
    c.name = "wok_tip"
    W = TASTER_WOK
    fn = c.ch["tool"]
    c.fn("tool", lambda fr: (lambda t: (t[0], t[1] - 0.008, t[2] + 0.002) + t[3:])(fn(fr)))
    # the wok is 2 cm further for the taster: lean in more
    for ch_, dv in (("hips", (5, 0, 0)), ("spine_01", (2, 0, 0)), ("neck", (-3, 0, 0)), ("head", (-4, 0, 0)), ("hips.loc", (0, -0.003, -0.001))):
        old = c.ch[ch_]
        c.fn(ch_, (lambda o, d: (lambda fr: add(o(fr), d)))(old, dv))
    lb = 0.036
    brace = R3(rim_f(lb, W) - 0.004, lb, RIM_Z + 0.009)
    hipL = W_of("L", R3(0.020, 0.030, 0.064))
    near = W_of("L", brace + Vector((0, 0.002, 0.008)))
    c.key("arm.L", [(0, hipL, EASE), (10, hipL, EASE), (16, near, "auto"), (19, W_of("L", brace), HIT), (62, W_of("L", brace), EASE), (66, near, "auto"), (74, hipL, EASE)])
    c.events = [(27, "contact", {}), (55, "drained", {})]
    wok_extras(c, W)
    return c


def clip_wok_tip_plate():
    """hold the plate by its near edge (fingers under, thumbs on top), lift it over the rim, tilt
    so the eggs slide off (release), a little shake, level, withdraw"""
    N = 72
    c = Clip("wok_tip_plate", N, loop=False)
    W = TASTER_WOK
    R, H = PLATE_R, 0.008
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    # hands on the near edge, 2 cm either side of the centre line (object-local z = -R)
    c.grips = {"L": dict(offset=(-0.020, -0.006, -(R - 0.006)), roll=90), "R": dict(offset=(0.020, -0.006, -(R - 0.006)), roll=-90)}
    c.tool_side, c.tool_name = "R", "plate"
    # key the near-edge midpoint (between the hands) and the tilt; the plate pivots about it
    ek = [(0, (0.044, 0.0, 0.074), EASE), (10, (0.042, 0.0, 0.070), EASE), (20, (0.050, 0.0, 0.086), "auto"), (28, (0.054, 0.0, 0.088), EASE),
          (44, (0.054, 0.0, 0.086), EASE), (48, (0.054, 0.0, 0.089), FAST), (52, (0.054, 0.0, 0.086), FAST), (60, (0.050, 0.0, 0.082), "auto"), (N, (0.044, 0.0, 0.074), EASE)]
    tk = [(0, 0, EASE), (10, -4, EASE), (20, 2, "auto"), (28, 6, EASE), (36, 22, EASE), (40, 36, FAST), (44, 34, "auto"), (48, 38, FAST), (52, 30, FAST), (60, 8, "auto"), (N, 0, EASE)]
    edge, tilt = Curve(ek), Curve(tk)

    def tool(fr):
        q = vessel_q(tilt(fr), 0.0)
        M = (q @ AL.TOOL_F0).to_matrix()
        base = R3(*edge(fr)) - M @ Vector((0, 0.002, -(R - 0.006)))
        return tool6(base, q)

    c.fn("tool", tool)
    C = CROUCH
    c.poses([
        (0, body((0, 0, 0), loc=(0, 0, 0)), EASE),
        (10, body((-3, 0, 0), (-1, 0, 0), (-2, 0, 0), (0, 0, 0), (-2, 0, 0), loc=(0, 0.001, -0.002)), EASE),
        (22, body((6, 0, 0), (2, 0, 0), (1, 0, 0), (-4, 0, 0), (-8, 0, 0), loc=(0, -0.003, 0.0)), "auto"),
        (34, body((2, 0, 0), (-1, 0, 0), (-3, 0, 0), (-6, 0, 0), (-12, 0, 0), loc=(0, 0.000, -0.003)), EASE),
        (40, body((6, 0, 0), (2, 0, 0), (1, 0, 0), (-5, 0, 0), (-8, 0, 0), loc=(0, -0.003, -0.005)), FAST),
        (46, body((3, 0, 0), (0, 0, 0), (-2, 0, 0), (-5, 0, 0), (-14, 0, 0), loc=(0, -0.001, 0.001)), "auto"),
        (62, body((2, 0, 0), (0, 0, 0), (-1, 0, 0), (-3, 0, 0), (-6, 2, 4), loc=(0, 0.0, 0.0)), EASE),
        (N, body((0, 0, 0), loc=(0, 0, 0)), EASE),
    ])
    c.lags.update({"head": 1.5, "neck": 1})
    feet(c, [(0, 0, 0, EASE), (20, 4, 4, "auto"), (52, 5, 5, EASE), (62, 0, 0, EASE)])
    c.poses([(0, {"curl.L": (55, 60, 65, 70), "curl.R": (55, 60, 65, 70), "elbow.L": (1, 0.3, -0.6), "elbow.R": (-1, 0.3, -0.6)})])
    c.poses([(0, {"tail": (-4, 6, 8, 10, 10, 20)}), (22, {"tail": (6, -4, 12, -6, 12, -12)}, EASE), (48, {"tail": (8, 8, 14, 12, 14, 22)}, FAST), (N, {"tail": (-4, 6, 8, 10, 10, 20)}, EASE)])
    c.tail_lag = 2.0
    c.poses([(0, {"face.smile": 0.3, "face.brow_up": 0.1, "face.brow_down": 0.0, "face.mouth_open": 0.0}), (24, {"face.brow_down": 0.3, "face.smile": 0.15}), (40, {"face.brow_up": 0.4, "face.brow_down": 0.0, "face.mouth_open": 0.25}), (50, {"face.smile": 0.6, "face.mouth_open": 0.0}), (N, {"face.smile": 0.4, "face.brow_up": 0.1})])
    c.events += [(40, "release", {}), (42, "contact", {}), (54, "landed", {})]
    wok_extras(c, W)
    return c


# =================================================================================
# wok_plate_catch — the taster on the counter behind the crate holds the plate out by its near
# edge, tracks the flicked eggs (eyes up), and catches them: the plate dips under the landing
# (CATCH frame) and the knees absorb it, a tiny wobble, a delighted look up at the chef.
# Starts together with the chef's slide_out (sync); the eggs land SLIDE_RELEASE + 15 frames in.
# =================================================================================
def clip_wok_plate_catch():
    N = 96
    catch = SLIDE_RELEASE + 15
    c = Clip("wok_plate_catch", N, loop=False)
    R = PLATE_R
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = {"L": dict(offset=(-0.020, -0.006, -(R - 0.006)), roll=90), "R": dict(offset=(0.020, -0.006, -(R - 0.006)), roll=-90)}
    c.tool_side, c.tool_name = "R", "plate"
    ek = [(0, (0.040, 0.0, 0.066), EASE), (20, (0.044, 0.0, 0.072), EASE), (catch - 12, (0.046, 0.0, 0.078), EASE), (catch - 1, (0.052, 0.0, 0.082), "auto"),
          (catch + 2, (0.046, 0.0, 0.062), HIT), (catch + 8, (0.045, 0.0, 0.075), "auto"), (catch + 13, (0.045, 0.0, 0.071), "auto"), (N, (0.040, 0.0, 0.068), EASE)]
    tk = [(0, 0, EASE), (catch - 1, 0, EASE), (catch + 2, 7, HIT), (catch + 8, -3, "auto"), (catch + 13, 1, "auto"), (N, 0, EASE)]
    edge, tilt = Curve(ek), Curve(tk)

    def tool(fr):
        q = vessel_q(tilt(fr), 0.0)
        M = (q @ AL.TOOL_F0).to_matrix()
        base = R3(*edge(fr)) - M @ Vector((0, 0.002, -(R - 0.006)))
        return tool6(base, q)

    c.fn("tool", tool)
    C = CROUCH
    c.poses([
        (0, body((0, 0, 0), loc=(0, 0, 0)), EASE),
        (20, body((2, 0, 0), (1, 0, 0), (0, 0, 0), (-6, 0, 0), (-10, 4, -6), loc=(0, -0.001, 0.0)), EASE),
        (SLIDE_RELEASE, body((0, 0, 0), (0, 0, 0), (-4, 0, 0), (-10, 2, -8), (-24, 8, -14), loc=(0, 0.0, 0.002)), EASE),
        (SLIDE_RELEASE + 8, body((2, 0, 0), (1, 0, 0), (-2, 0, 0), (-8, 1, -4), (-14, 4, -6), loc=(0, -0.001, 0.001)), "auto"),
        (catch - 1, body((6, 0, 0), (2, 0, 0), (1, 0, 0), (-4, 0, 0), (0, 0, 0), loc=(0, -0.003, 0.001)), "auto"),
        (catch + 3, body((8, 0, 0), (3, 0, 0), (2, 0, 0), (-6, 0, 0), (-8, 0, 0), loc=(0, 0.002, -0.011)), HIT),
        (catch + 6, body((7, 0, 0), (3, 0, 0), (2, 0, 0), (-6, 0, 0), (-10, 0, 0), loc=(0, 0.002, -0.010)), EASE),
        (catch + 10, body((1, 0, 0), (0, 0, 0), (-2, 0, 0), (-4, 0, 0), (-4, 0, 0), loc=(0, 0.0, 0.001)), "auto"),
        (catch + 18, body((0, 0, 0), (0, 0, 0), (-3, 0, 0), (-4, 0, 0), (-12, -4, 8), loc=(0, 0.0, 0.0)), EASE),
        (N, body((0, 0, 0), (0, 0, 0), (-2, 0, 0), (-4, 0, 0), (-10, -4, 6), loc=(0, 0, 0)), EASE),
    ])
    c.lags.update({"head": 1.5, "neck": 1})
    feet(c, [(0, 0, 0, EASE), (catch - 2, 0, 0, EASE), (catch + 3, -4, -4, HIT), (catch + 12, 0, 0, EASE)])
    c.poses([(0, {"curl.L": (55, 60, 65, 70), "curl.R": (55, 60, 65, 70), "elbow.L": (1, 0.3, -0.6), "elbow.R": (-1, 0.3, -0.6)})])
    c.poses([(0, {"tail": (-4, 6, 8, 10, 10, 20)}), (catch, {"tail": (-6, 4, 8, 6, 10, 10)}), (catch + 4, {"tail": (16, -10, 20, -16, 18, -30)}, FAST), (catch + 16, {"tail": (2, 8, 10, 12, 10, 24)}), (N, {"tail": (-4, 6, 8, 10, 10, 20)}, EASE)])
    c.tail_lag = 1.6
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (catch - 4, {"ear_01.L": (12, 0, -4), "ear_01.R": (12, 0, 4)}), (catch + 3, {"ear_01.L": (-18, 0, 6), "ear_01.R": (-16, 0, -6)}, FAST), (catch + 14, {"ear_01.L": (4, 0, -2), "ear_01.R": (4, 0, 2)}), (N, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.5})
    c.poses([(0, {"face.smile": 0.3, "face.brow_up": 0.2, "face.mouth_open": 0.0, "face.blink_L": 0, "face.blink_R": 0}), (SLIDE_RELEASE, {"face.brow_up": 0.8, "face.mouth_open": 0.3, "face.smile": 0.2}),
             (catch, {"face.mouth_open": 0.5, "face.blink_L": 0.0, "face.blink_R": 0.0}), (catch + 3, {"face.blink_L": 0.7, "face.blink_R": 0.7, "face.mouth_open": 0.2}, FAST), (catch + 8, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.9, "face.brow_up": 0.5}), (N, {"face.smile": 0.7, "face.brow_up": 0.2, "face.mouth_open": 0.0})])
    c.events += [(catch, "catch", {}), (catch, "contact", {})]
    c.extras["noBlink"] = [[(SLIDE_RELEASE - 6) / AL.FPS, catch / AL.FPS]]
    return c


# =================================================================================
# seasoner: pinch_take_cellar / pinch_take_jar (lean over, reach in, pinch, lift it to the eyes,
# a sniff, satisfied) and wok_pinch (the flourish: wind up low and coiled, sweep up onto the toes,
# the fingers spring open at 'release', follow-through high with a wrist flick, a little bow).
# The counter is the root plane; the vessel stands TAKE_DIST ahead (the director's standoff).
# =================================================================================
TAKE_DIST = 0.07


def _pinch_take(name, rim_h, inside_h, vessel_r):
    N = 54
    c = Clip(name, N, loop=False)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    f_in = TAKE_DIST - vessel_r * 0.62
    WR = lambda f, l, z: W_of("R", R3(f, l, z))
    c.poses([
        (0, {"arm.R": WR(0.016, -0.030, 0.064), "hand.R": ME((10, 60, -40)), "curl.R": (30, 40, 45, 50)}, EASE),
        (10, {"arm.R": WR(TAKE_DIST - vessel_r - 0.006, -0.010, rim_h + 0.016), "hand.R": ME((40, 20, -80)), "curl.R": (10, 20, 30, 40)}, "auto"),
        (16, {"arm.R": WR(f_in, -0.006, inside_h + 0.008), "hand.R": ME((70, 20, -80))}, EASE),
        (20, {"curl.R": (10, 20, 30, 40)}), (23, {"curl.R": (70, 75, 85, 90)}, FAST),
        (26, {"arm.R": WR(f_in - 0.002, -0.006, inside_h + 0.012)}, EASE),
        (34, {"arm.R": WR(0.040, -0.020, 0.100), "hand.R": ME((-30, 30, -60))}, "auto"),
        (40, {"arm.R": WR(0.042, -0.018, 0.104)}, EASE), (46, {"arm.R": WR(0.040, -0.020, 0.100)}, EASE),
        (N, {"arm.R": WR(0.026, -0.026, 0.080), "hand.R": ME((0, 40, -60))}, EASE),
    ])
    c.poses([(0, {"arm.L": W_of("L", R3(0.016, 0.028, 0.064)), "hand.L": (10, 60, -40), "curl.L": (30, 40, 45, 50), "elbow.L": (1, 0.4, -0.6), "elbow.R": (-1, 0.4, -0.4)}, EASE),
             (16, {"arm.L": W_of("L", R3(0.012, 0.034, 0.056))}, EASE), (40, {"arm.L": W_of("L", R3(0.016, 0.028, 0.064))}, EASE)])
    C = CROUCH
    low = rim_h < 0.06
    stoop = {"hips": (30 if low else 18, 0, -3), "spine_01": (12 if low else 7, 0, -1), "spine_02": (9 if low else 5, 0, -1), "chest": (6 if low else 3, 0, -2), "neck": (-22, 0, 4), "head": (-30, 4, 12)}
    up = {"hips": (2, 0, 0), "spine_01": (1, 0, 0), "spine_02": (0, 0, 0), "chest": (0, 0, 0), "neck": (-2, 0, 0), "head": (-2, 0, 0)}
    peer = {"hips": (2, 0, -2), "spine_01": (0, 0, -1), "spine_02": (0, 0, -1), "chest": (-2, 0, -2), "neck": (0, 0, -4), "head": (10, -6, -14)}
    c.poses([
        (0, dict(up, **{"hips.loc": (0, 0, C)}), EASE),
        (16, dict(stoop, **{"hips.loc": (0, 0.010 if low else 0.004, C - (0.014 if low else 0.002))}), EASE),
        (24, dict(stoop, **{"hips.loc": (0, 0.010 if low else 0.004, C - (0.015 if low else 0.003))}), EASE),
        (34, dict(peer, **{"hips.loc": (0, 0.0, C + 0.001)}), "auto"),
        (46, dict(lean_body(0, peer, {"head": (2, 2, 2)}), **{"hips.loc": (0, 0.0, C)}), EASE),
        (N, dict(up, **{"hips.loc": (0, 0, C)}), EASE),
    ])
    c.lags.update({"head": 1.5, "neck": 1})
    tip = 0 if low else 14
    c.poses([(0, {"foot.L": (0.004, 0.002, 0, 12, 0, 0), "foot.R": MF((0.004, -0.004, 0, 14, 0, 0))}, EASE), (16, {"foot.L": (0.004, 0.002, 0, 12, tip, -tip * 0.4), "foot.R": MF((0.004, -0.004, 0, 14, tip, -tip * 0.4))}, EASE),
             (26, {"foot.L": (0.004, 0.002, 0, 12, tip, -tip * 0.4), "foot.R": MF((0.004, -0.004, 0, 14, tip, -tip * 0.4))}, EASE), (34, {"foot.L": (0.004, 0.002, 0, 12, 0, 0), "foot.R": MF((0.004, -0.004, 0, 14, 0, 0))}, EASE)])
    w0 = {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}
    tw = lambda a: {"whiskers.L": (-a, 0, a * 0.6), "whiskers.R": (-a, 0, -a * 0.6), "nose": (-a * 0.8, 0, 0)}
    c.poses([(0, w0), (38, w0), (40, tw(12), FAST), (42, w0), (44, tw(10), FAST), (47, w0, EASE)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (16, {"tail": (12, -4, 18, -6, 14, -10)}), (34, {"tail": (-4, 8, 10, 12, 10, 24)}), (N, {"tail": (-6, 6, 10, 10, 10, 20)}, EASE)])
    c.tail_lag = 2.0
    c.poses([(0, {"face.smile": 0.25, "face.brow_up": 0.1, "face.sniff": 0.0, "face.brow_down": 0.0}), (16, {"face.brow_down": 0.3}), (34, {"face.brow_down": 0.0, "face.brow_up": 0.4}),
             (40, {"face.sniff": 0.9}, FAST), (42, {"face.sniff": 0.1}), (44, {"face.sniff": 0.8}, FAST), (48, {"face.sniff": 0.0, "face.smile": 0.6}), (N, {"face.smile": 0.45, "face.brow_up": 0.1})])
    c.events += [(23, "grab", {"hand": "R"}), (23, "contact", {})]
    return c


def clip_pinch_take_cellar():
    return _pinch_take("pinch_take_cellar", 0.044, 0.028, 0.045)


def clip_pinch_take_jar():
    return _pinch_take("pinch_take_jar", 0.085, 0.060, 0.032)


def clip_wok_pinch():
    N = 66
    rel = 30
    c = Clip("wok_pinch", N, loop=False)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    WR = lambda f, l, z: W_of("R", R3(f, l, z))
    c.poses([
        (0, {"arm.R": WR(0.026, -0.026, 0.080), "hand.R": ME((0, 40, -60)), "curl.R": (70, 75, 85, 90)}, EASE),
        (14, {"arm.R": WR(-0.004, -0.036, 0.060), "hand.R": ME((30, 60, -20))}, EASE),
        (20, {"arm.R": WR(-0.006, -0.036, 0.058)}, EASE),
        (rel - 3, {"arm.R": WR(0.030, -0.026, 0.104), "hand.R": ME((-30, 20, -60))}, FAST),
        (rel, {"arm.R": WR(0.036, -0.020, 0.116), "hand.R": ME((-60, 10, -70))}, FAST),
        (rel + 1, {"curl.R": (70, 75, 85, 90)}), (rel + 3, {"curl.R": (0, 5, 10, 15)}, FAST),
        (rel + 6, {"arm.R": WR(0.032, -0.018, 0.122), "hand.R": ME((-90, 0, -70))}, "auto"),
        (rel + 12, {"arm.R": WR(0.028, -0.022, 0.116), "hand.R": ME((-70, 20, -60)), "curl.R": (10, 15, 20, 25)}, EASE),
        (N, {"arm.R": WR(0.016, -0.030, 0.064), "hand.R": ME((10, 60, -40)), "curl.R": (30, 40, 45, 50)}, EASE),
    ])
    c.poses([(0, {"arm.L": W_of("L", R3(0.016, 0.028, 0.064)), "hand.L": (10, 60, -40), "curl.L": (30, 40, 45, 50), "elbow.L": (1, 0.4, -0.6), "elbow.R": (-1, 0.3, -0.5)}, EASE),
             (16, {"arm.L": W_of("L", R3(0.024, 0.034, 0.080)), "hand.L": (0, 30, -60)}, EASE), (rel, {"arm.L": W_of("L", R3(-0.004, 0.036, 0.066))}, FAST), (rel + 14, {"arm.L": W_of("L", R3(0.004, 0.030, 0.060)), "hand.L": (0, 80, 0), "curl.L": (60, 65, 70, 75)}, EASE),
             (N, {"arm.L": W_of("L", R3(0.016, 0.028, 0.064)), "hand.L": (10, 60, -40), "curl.L": (30, 40, 45, 50)}, EASE)])
    C = CROUCH
    up = {"hips": (2, 0, 0), "spine_01": (1, 0, 0), "spine_02": (0, 0, 0), "chest": (0, 0, 0), "neck": (-2, 0, 0), "head": (-6, 0, 0)}
    coil = {"hips": (10, -3, -10), "spine_01": (4, -2, -6), "spine_02": (3, -2, -6), "chest": (2, -2, -8), "neck": (-4, 0, 6), "head": (-10, 2, 10)}
    sweep = {"hips": (-4, 3, 8), "spine_01": (-3, 2, 4), "spine_02": (-3, 2, 4), "chest": (-8, 3, 8), "neck": (-2, 0, -2), "head": (-12, -2, -4)}
    bow_ = {"hips": (-2, 0, 2), "spine_01": (-2, 0, 1), "spine_02": (-2, 0, 1), "chest": (-6, 0, 2), "neck": (2, 0, 0), "head": (-14, -6, -6)}
    c.poses([
        (0, dict(up, **{"hips.loc": (0, 0, C)}), EASE),
        (16, dict(coil, **{"hips.loc": (-0.0015, 0.002, C - 0.004)}), EASE),
        (20, dict(lean_body(0, coil, {"hips": (1, 0, -1)}), **{"hips.loc": (-0.0016, 0.002, C - 0.0045)}), EASE),
        (rel, dict(sweep, **{"hips.loc": (0.001, -0.002, C + 0.004)}), FAST),
        (rel + 8, dict(lean_body(0, sweep, {"chest": (-2, 0, 0)}), **{"hips.loc": (0.0012, -0.002, C + 0.005)}), "auto"),
        (rel + 18, dict(bow_, **{"hips.loc": (0, 0.0, C - 0.002)}), EASE),
        (rel + 24, dict(lean_body(0, bow_, {"hips": (1, 0, 0)}), **{"hips.loc": (0, 0.0, C - 0.002)}), EASE),
        (N, dict(up, **{"hips.loc": (0, 0, C)}), EASE),
    ])
    c.lags.update({"spine_02": 0.8, "chest": 1.2, "neck": 2, "head": 2.5})
    st = lambda rl, rr: {"foot.L": (0.004, 0.002, 0, 12, rl, -rl * 0.4), "foot.R": MF((0.004, -0.004, 0, 14, rr, -rr * 0.4))}
    c.poses([(0, st(0, 0), EASE), (16, st(0, 4), EASE), (rel, st(18, 20), FAST), (rel + 8, st(20, 22), "auto"), (rel + 16, st(0, 0), EASE)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (16, {"tail": (-8, -10, 8, -16, 8, -30)}, EASE), (rel + 2, {"tail": (14, 16, 20, 26, 18, 50)}, FAST), (rel + 16, {"tail": (2, -6, 12, -10, 12, -20)}), (N, {"tail": (-6, 6, 10, 10, 10, 20)}, EASE)])
    c.tail_lag = 1.6
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (16, {"ear_01.L": (-8, 0, 2), "ear_01.R": (-8, 0, -2)}), (rel + 2, {"ear_01.L": (18, 0, -6), "ear_01.R": (16, 0, 6)}, FAST), (rel + 14, {"ear_01.L": (-4, 0, 2), "ear_01.R": (-4, 0, -2)}), (N, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.5})
    c.poses([(0, {"face.smile": 0.4, "face.brow_up": 0.1, "face.brow_down": 0.0, "face.mouth_open": 0.0, "face.blink_L": 0, "face.blink_R": 0}), (16, {"face.brow_down": 0.4, "face.smile": 0.3}),
             (rel, {"face.brow_down": 0.0, "face.brow_up": 0.8, "face.mouth_open": 0.45, "face.smile": 0.8}, FAST), (rel + 10, {"face.mouth_open": 0.1, "face.smile": 1.0}),
             (rel + 20, {"face.blink_L": 0.8, "face.blink_R": 0.8, "face.brow_up": 0.3}), (rel + 26, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.6}), (N, {"face.smile": 0.4})])
    c.events += [(rel + 2, "release", {"hand": "R"}), (rel + 12, "contact", {})]
    return c


# =================================================================================
# wok_hold — the chef's idle while he waits with the spoon (fills director waits instead of the
# generic two-handed 'hold'): spoon resting on the near slope under a light right hand, left hand
# on the rim, weight drifting; a lazy nudge of the curds, a glance off to his left (where the
# helpers come from) and back, a sniff.
# =================================================================================
def clip_wok_hold():
    N = 150
    c = Clip("wok_hold", N)
    _stir_common(c, N, 1)
    bk = [(0, 0.116, 0.002, 0.0, EASE), (40, 0.116, 0.002, 0.0, EASE), (48, 0.132, 0.010, 0.0, "auto"), (54, 0.120, 0.004, 0.006, FAST), (60, 0.114, 0.000, 0.0, EASE), (150, 0.116, 0.002, 0.0, EASE)]
    bow = Curve([(f, (fw, l, lift), m) for f, fw, l, lift, m in bk], N)
    gui = Curve([(0, (0.038, -0.040, 0.084), EASE), (48, (0.046, -0.036, 0.080), "auto"), (60, (0.037, -0.041, 0.085), EASE)], N)

    def tool(fr):
        fw, l, lift = bow(fr)
        return spoon_tool(R3(fw, l, wok_z(fw, l) + BOWL_CLEAR + lift), R3(*gui(fr)))

    c.fn("tool", tool)
    c.poses([(0, {"curl.R": (55, 60, 66, 72)}), (44, {"curl.R": (72, 78, 84, 88)}, EASE), (62, {"curl.R": (55, 60, 66, 72)}, EASE)])
    C = CROUCH_W
    base = {"hips": (12, 0, 0), "spine_01": (4, 0, 0), "spine_02": (3, 0, 0), "chest": (3, 0, 0), "neck": (-12, 0, 0), "head": (-18, 0, 0)}
    c.poses([
        (0, dict(lean_body(0, base, {"hips": (0, 2, 3), "head": (0, -2, 3)}), **{"hips.loc": (0.0016, -0.001, C)}), EASE),
        (40, dict(lean_body(0, base, {"hips": (0, 1, 2)}), **{"hips.loc": (0.0012, -0.0012, C)}), EASE),
        (48, dict(lean_body(0, base, {"hips": (4, 1, 3), "chest": (2, 0, 3)}), **{"hips.loc": (0.0012, -0.004, C - 0.002)}), "auto"),
        (60, dict(lean_body(0, base, {"hips": (0, 0, 0)}), **{"hips.loc": (0.0, -0.001, C)}), EASE),
        (78, dict(lean_body(0, base, {"hips": (0, -2, -2), "spine_02": (0, 0, 2), "chest": (-2, -1, 4), "neck": (0, 2, 12), "head": (2, 6, 26)}), **{"hips.loc": (-0.0008, -0.0008, C)}), EASE),
        (98, dict(lean_body(0, base, {"hips": (0, -2, -2), "chest": (-2, -1, 3), "neck": (0, 2, 11), "head": (4, 4, 22)}), **{"hips.loc": (-0.0010, -0.0008, C)}), EASE),
        (112, dict(lean_body(0, base, {"hips": (0, 2, 3), "head": (-2, -2, 2)}), **{"hips.loc": (0.0016, -0.001, C)}), EASE),
    ])
    c.lags.update({"chest": 2, "neck": 3, "head": 4})
    feet(c, [(0, 0, 3, EASE), (60, 0, 3, EASE), (74, 4, 0, EASE), (104, 4, 0, EASE), (116, 0, 3, EASE)])
    c.poses([(0, {"tail": (-4, 8, 8, 12, 10, 24)}, EASE), (70, {"tail": (-6, -6, 8, -10, 10, -22)}, EASE), (120, {"tail": (-4, 8, 8, 12, 10, 24)}, EASE)])
    c.tail_lag = 3
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (74, {"ear_01.L": (10, 0, -4), "ear_01.R": (-4, 0, 2)}), (100, {"ear_01.L": (6, 0, -2), "ear_01.R": (0, 0, 0)}), (118, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 3, "ear_01.R": 4})
    c.poses([(0, {"face.smile": 0.3, "face.sniff": 0.0, "face.brow_up": 0.0}), (24, {"face.sniff": 0.0}), (26, {"face.sniff": 0.8}, FAST), (28, {"face.sniff": 0.1}), (30, {"face.sniff": 0.7}, FAST), (33, {"face.sniff": 0.0}),
             (76, {"face.brow_up": 0.4, "face.smile": 0.4}), (100, {"face.brow_up": 0.2}), (120, {"face.smile": 0.3, "face.brow_up": 0.0})])
    return c


CLIPS = [clip_wok_hold, clip_wok_stir, clip_wok_fold, clip_wok_oil, clip_pour, clip_slide_out, clip_wok_sniff, clip_chef_react, clip_taste_spoon,
         clip_wok_tip, clip_wok_tip_plate, clip_wok_plate_catch, clip_pinch_take_cellar, clip_pinch_take_jar, clip_wok_pinch]


# =================================================================================
# audit: reach, grip error, bowl contact, rim clearance and body clearance per clip (Blender)
# =================================================================================
# body volumes (rest positions, attached to a bone, radius) approximating rat.glb's mesh
BODY_SPHERES = [
    ("head", (0.0, -0.004, 0.136), 0.028), ("head", (0.0, -0.040, 0.119), 0.018), ("head", (0.0, -0.062, 0.124), 0.012),
    ("chest", (0.0, 0.004, 0.088), 0.022), ("spine_01", (0.0, 0.002, 0.060), 0.026),
]


def held_points(c, p):
    """root-space sample points of the held tool (spoon shaft and bowl, or vessel rim and base)"""
    if p.tool is None:
        return []
    tp, tq = p.tool
    if c.tool_name in ("spoon", "tasting_spoon"):
        d = tq @ Vector((0, -1, 0))
        return [tp + d * (-SPOON_BACK + (SPOON_BOWL + SPOON_BACK) * k / 16) for k in range(17)]
    R = {"dish": DISH_R, "egg_bowl": EGG_BOWL_R, "plate": PLATE_R}.get(c.tool_name, 0.03)
    H = R * (0.95 if c.tool_name != "plate" else 0.12)
    t6 = tool6(tp, tq)
    pts = [vessel_point(t6, (0, 0, 0))]
    for k in range(12):
        a = 2 * math.pi * k / 12
        pts.append(vessel_point(t6, (R * math.cos(a), H, R * math.sin(a))))
        pts.append(vessel_point(t6, (R * 0.7 * math.cos(a), H * 0.35, R * 0.7 * math.sin(a))))
    return pts


def audit(rig_path, only=None):
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(rig_path), bone_heuristic="TEMPERANCE")
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    rest = AL.Rest(arm)
    for fn in CLIPS:
        c = fn()
        if only and c.name not in only:
            continue
        nfr = c.length + (0 if c.loop else 1)
        worst = dict(gripR=0.0, gripL=0.0, armL=0.0, armR=0.0, bowl_lo=9.0, bowl_hi=-9.0, shaft=9.0, body=9.0, rimbody=9.0, snout=9.0)
        wf = {}
        wok = c.extras.get("wok", {}).get("center", CHEF_WOK)

        def lo(k, v, fr):
            if v < worst[k]:
                worst[k], wf[k] = v, fr

        def hi(k, v, fr):
            if v > worst[k]:
                worst[k], wf[k] = v, fr

        for fr in range(nfr):
            p = AL.solve_frame(c, rest, fr)
            Dc, P = p.fk()
            for s in ("L", "R"):
                if c.arm_mode.get(s) == "grip" and p.tool is not None and s in c.grips:
                    tp, tq = p.tool
                    off = Vector(AL._vec(c.get(f"grip.{s}", fr, c.grips[s].get("offset", (0, 0, 0)))))
                    hi("grip" + s, (tp + tq @ off - p.point(f"hand.{s}", rest.head(f"prop.{s}"))).length, fr)
                elif c.arm_mode.get(s) == "ik" and c.arm_space.get(s) == "root" and c.ch.get(f"arm.{s}") is not None:
                    want = rest.head(f"hand.{s}") + Vector(AL._vec(c.get(f"arm.{s}", fr)))
                    hi("arm" + s, (want - P[f"hand.{s}"]).length, fr)
            pts = held_points(c, p)
            if p.tool is not None and c.tool_name in ("spoon", "tasting_spoon"):
                tp, tq = p.tool
                d = tq @ Vector((0, -1, 0))  # tool +Y (tip) = (tq @ TOOL_F0) @ +Y
                B = tp + d * SPOON_BOWL
                fw, l = -B.y, B.x
                gap = B.z - wok_z(fw, l, wok)
                if wok_r(fw, l, wok) < WOK_R:
                    lo("bowl_lo", gap, fr)
                    hi("bowl_hi", gap, fr)
            for q_ in pts:
                fw2, l2 = -q_.y, q_.x
                r2 = wok_r(fw2, l2, wok)
                if r2 < WOK_R + 0.004 and c.extras.get("wok"):
                    lim = wok_z(fw2, l2, wok) if r2 < WOK_R - 0.004 else RIM_Z
                    if r2 > WOK_R - 0.012 or c.tool_name in ("spoon", "tasting_spoon"):
                        lo("shaft", q_.z - lim, fr)
                for k, (bn, rp, rad) in enumerate(BODY_SPHERES):
                    ctr = p.point(bn, Vector(rp))
                    lo("body", (q_ - ctr).length - rad, "%d%s" % (fr, "hmnco"[k]))
            # snout (muzzle, nose) vs the wok: above the rim near the rim, above the surface inside
            if c.extras.get("wok"):
                for bn, rp, rad in BODY_SPHERES[1:3]:
                    ctr = p.point(bn, Vector(rp))
                    r3 = wok_r(-ctr.y, ctr.x, wok)
                    if r3 < WOK_R + rad:
                        lim = RIM_Z if abs(r3 - WOK_R) < rad + 0.004 else wok_z(-ctr.y, ctr.x, wok)
                        lo("snout", ctr.z - rad - lim, fr)
            # body vs the wok rim (no belly inside the steel)
            if c.extras.get("wok"):
                for bn, rp, rad in BODY_SPHERES[3:]:
                    ctr = p.point(bn, Vector(rp))
                    d3 = abs(wok_r(-ctr.y, ctr.x, wok) - WOK_R)
                    if ctr.z - rad < RIM_Z:
                        lo("rimbody", d3 - rad, fr)
        print("AUDIT %-16s " % c.name + "  ".join("%s=%.1fmm@%s" % (k, v * 1000, wf.get(k, "-")) for k, v in worst.items() if abs(v) < 5))


if __name__ == "__main__" and "--audit" in sys.argv:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    argv = [x for x in argv if x != "--audit"]
    a = dict(zip(argv[::2], argv[1::2]))
    audit(a.get("--rig", "assets/models/rat.glb"), set(a["--only"].split(",")) if "--only" in a else None)
