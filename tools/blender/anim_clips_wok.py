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
BOWL_CLEAR = 0.0085   # spoon axis above the surface when the bowl's back touches it
DISH_R = 0.022        # the ramekin (oil, scallion whites); requested stand-in size (director's is 0.03)
EGG_BOWL_R = 0.032    # the pouring bowl the clip is authored for (see agent notes: prop scale)
PLATE_R = 0.06        # 'plate' stand-in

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
        (22, 0.106, -0.006, 0.000, EASE), (27, 0.121, -0.014, 0.000, "auto"), (33, 0.141, -0.025, 0.000, EASE),
        (36, 0.139, -0.023, 0.007, FAST), (40, 0.123, -0.010, 0.015, "auto"),
    ]
    bow = Curve([(f, (fw, l, lift), m) for f, fw, l, lift, m in bk], N)
    gk = [
        (0, (0.040, -0.026, 0.091), EASE), (11, (0.057, -0.017, 0.079), EASE), (18, (0.044, -0.027, 0.093), "auto"),
        (22, (0.040, -0.031, 0.090), EASE), (33, (0.055, -0.037, 0.078), EASE), (40, (0.044, -0.031, 0.093), "auto"),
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
    base = {"hips": (16, 0, 0), "spine_01": (6, 0, 0), "spine_02": (5, 0, 0), "chest": (5, 0, 0), "neck": (-3, 0, 0), "head": (-6, 0, 0)}
    pushA = {"hips": (4, 1.5, 3), "spine_01": (1, 1, 2), "spine_02": (1, 1, 2), "chest": (1, 1.5, 4), "neck": (-1, -1, -2), "head": (-2, -1, -3)}
    pushB = {k: (v[0], -v[1], -v[2]) for k, v in pushA.items()}
    rel = {"hips": (-1, 0, 0), "chest": (-1, 0, 0), "head": (1, 0, 0)}
    c.poses([
        (41, dict(lean_body(0, base, {}), **{"hips.loc": (0.0, -0.0008, C)}), EASE),
        (8, dict(lean_body(0, base, pushA), **{"hips.loc": (0.0016, -0.0046, C - 0.0026)}), EASE),
        (14, dict(lean_body(0, base, rel), **{"hips.loc": (0.0005, -0.0004, C - 0.0006)}), "auto"),
        (19, dict(lean_body(0, base, {}), **{"hips.loc": (-0.0001, -0.0008, C)}), EASE),
        (30, dict(lean_body(0, base, pushB), **{"hips.loc": (-0.0016, -0.0046, C - 0.0026)}), EASE),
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


def vessel_grips(c, R, h, side_in=0.003):
    """hands on the outside of the wall at height h (vessel-local), palms in"""
    r = math.sqrt(max(R * R - (R - h) ** 2, 0.0)) if h < R else R
    x = r + side_in
    c.arm_mode = {"L": "grip", "R": "grip"}
    # grip offsets live in the tool's tq frame (object frame = tq @ TOOL_F0, a half turn about Z),
    # so object-local (x, y, z) is tq-local (-x, -y, z): the right hand (object -x) is tq +x
    c.grips = {"R": dict(offset=(x, -h, 0.0), roll=-90), "L": dict(offset=(-x, -h, 0.0), roll=90)}
    c.tool_side = "R"


LEAN0 = {"hips": (12, 0, 0), "spine_01": (4, 0, 0), "spine_02": (3, 0, 0), "chest": (2, 0, 0), "neck": (-4, 0, 0), "head": (-8, 0, 0)}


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
    c.grips = {"R": dict(offset=(R + 0.0025, -0.7 * H, -0.004), roll=-90)}
    c.tool_side, c.tool_name = "R", "dish"
    lb = 0.036
    brace = R3(rim_f(lb) - 0.004, lb, RIM_Z + 0.009)
    lipk = [
        (0, (0.064, -0.026, 0.093), EASE), (8, (0.060, -0.028, 0.097), EASE), (18, (0.072, -0.022, 0.090), "auto"),
        (24, (0.075, -0.018, 0.084), EASE), (36, (0.077, -0.016, 0.082), "auto"), (48, (0.075, -0.024, 0.083), EASE),
        (53, (0.073, -0.026, 0.085), "auto"), (57, (0.069, -0.027, 0.090), FAST), (64, (0.066, -0.026, 0.093), "auto"), (78, (0.064, -0.026, 0.093), EASE),
    ]
    tk = [(0, 0, EASE), (8, -6, EASE), (18, 14, "auto"), (24, 42, "auto"), (28, 46, EASE), (48, 50, EASE), (53, 52, EASE), (57, -8, FAST), (61, 4, "auto"), (66, 0, EASE)]
    yk = [(0, 18, EASE), (18, 26, "auto"), (36, 18, "auto"), (52, 8, EASE), (66, 18, EASE)]
    c.fn("tool", vessel_tool_fn(Curve(lipk), Curve(tk), Curve(yk), R, H))
    c.poses([(0, {"arm.L": W_of("L", brace), "hand.L": (24, -6, -78), "elbow.L": (1.0, 0.5, -0.1), "curl.L": (50, 58, 62, 68), "elbow.R": (-1.0, 0.2, -0.6)})])
    c.poses([(0, {"curl.R": (60, 66, 70, 74)}), (24, {"curl.R": (68, 72, 76, 80)}), (66, {"curl.R": (60, 66, 70, 74)})])
    hd = lambda d: add((-10, 4, 10), d)
    c.poses([
        (0, body((2, 0, -2), (0, 0, -1), (0, 0, -2), (-6, 0, 2), hd((0, 0, 0)), loc=(0, 0.000, 0)), EASE),
        (8, body((-1, 0, -2), (-1, 0, -1), (-2, 0, -2), (-5, 0, 2), hd((-3, 0, 0)), loc=(0, 0.0015, 0.0008)), EASE),
        (18, body((5, 1, -3), (2, 0, -1), (1, 0, -3), (-8, 2, 4), hd((-6, 2, 4)), loc=(-0.0006, -0.002, -0.0010))),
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




POUR_TURN = 30.0  # the chef turns this far left of the wok for the pour (place pour_face), so the
                  # bowl sits at his right front, clear of the muzzle, with both hands on it
POUR_WOK = (CHEF_WOK * math.cos(math.radians(POUR_TURN)), -CHEF_WOK * math.sin(math.radians(POUR_TURN)))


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
    rs = math.sqrt(max(R * R - (R - h) ** 2, 0.0)) + 0.003
    # hands at the bowl's back-left and back-right (object-local; front = toward the wok)
    aL, aR = math.radians(118), math.radians(-128)
    oL = (rs * math.sin(aL), h, rs * math.cos(aL))
    oR = (rs * math.sin(aR), h, rs * math.cos(aR))
    c.grips = {"L": dict(offset=(-oL[0], -oL[1], oL[2]), roll=90), "R": dict(offset=(-oR[0], -oR[1], oR[2]), roll=-90)}
    c.tool_side, c.tool_name = "R", "egg_bowl"
    yaw0 = -POUR_TURN - 4
    lipk = [
        (0, (0.066, -0.038, 0.094), EASE), (10, (0.065, -0.038, 0.090), EASE), (22, (0.072, -0.042, 0.098), "auto"),
        (30, (0.075, -0.044, 0.094), EASE), (40, (0.075, -0.044, 0.094), EASE), (50, (0.077, -0.045, 0.090), "auto"),
        (74, (0.078, -0.046, 0.086), EASE), (80, (0.078, -0.046, 0.088), FAST), (84, (0.078, -0.046, 0.085), FAST),
        (88, (0.078, -0.046, 0.088), FAST), (96, (0.072, -0.042, 0.096), "auto"), (108, (0.066, -0.038, 0.094), EASE),
    ]
    tk = [(0, 0, EASE), (10, -3, EASE), (22, 8, "auto"), (30, 28, EASE), (40, 28, EASE), (48, 42, "auto"), (74, 60, EASE), (80, 66, FAST), (84, 58, FAST), (88, 66, FAST), (94, 18, "auto"), (100, -4, "auto"), (108, 0, EASE)]
    yk = [(0, yaw0, EASE), (108, yaw0, EASE)]
    c.fn("tool", vessel_tool_fn(Curve(lipk), Curve(tk), Curve(yk), R, H))
    hd = lambda d: add((-14, 6, 16), d)
    nk = lambda d: add((-6, 4, 6), d)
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
    c.extras["face"] = "pour_face"
    wok_extras(c, POUR_WOK)
    return c


CLIPS = [clip_wok_stir, clip_wok_oil, clip_pour]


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
        worst = dict(gripR=0.0, gripL=0.0, armL=0.0, armR=0.0, bowl_lo=9.0, bowl_hi=-9.0, shaft=9.0, body=9.0, rimbody=9.0)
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
