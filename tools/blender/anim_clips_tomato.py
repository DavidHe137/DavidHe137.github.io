"""Tomato unit clips (SPEC §18 step 3): score, scoop, dip, dip_ice, tip, carry_spider, peel,
put_board, wedge. Rats: scorer, blancher, peeler_1/2, chopper.

Authoring style follows anim_clips_core/station (key poses on the control rig, solved per frame
and baked). Root space is Blender armature space: +X = character left, -Y = forward, +Z = up.
Use F(x, fwd, z) to write points with "forward" as a positive number.

Every reach-sensitive number is a named constant below (§20 may change the rat). Station
geometry is a constant too and is exported in each clip's extras (`station`) so the director
data (content/scene/animation/tomato.json) and the preview page agree with the clip.

Geometry check (prints hand-reach errors and head / prop clearances per key frame):
    blender -b --factory-startup -P tools/blender/anim_clips_tomato.py -- --check score[,dip...] \
        [--rig assets/models/rat.glb] [--frames 0,10,20]
"""
import sys, os, math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim_common import *  # noqa: F401,F403
from mathutils import Vector, Quaternion

# ---------------------------------------------------------------------------------
# Real-rig dimensions (rat.glb, chef proportions; Blender root space). §20 may change these.
# ---------------------------------------------------------------------------------
SHOULDER = (0.0165, 0.0, 0.095)  # upper_arm head (left; mirror x for right)
REACH = 0.038                    # upper_arm + forearm, shoulder joint -> wrist
HIPS_Z = 0.05
NOSE = (0.0, 0.0575, 0.128)      # nose bone head: (x, fwd, z)
EYE_Z = 0.1406

# ---------------------------------------------------------------------------------
# Food / tool geometry (stand-ins until props ships dyn_tomato / dyn_paring_knife).
# Tomato origin is its bottom contact point (director stand-in convention).
# ---------------------------------------------------------------------------------
TOM_R = 0.028          # radius
TOM_H = 0.0504         # height (stand-in is a sphere squashed to 0.9 in y)
TOM_CZ = 0.026         # centre height above its origin
HELD_DROP = 0.012      # director: held object origin = midpoint of prop.L/prop.R - 0.012
PARING_TIP = 0.052     # paring knife: grip -> tip (along the tool +Y)
PARING_EDGE = 0.006    # edge below the grip axis
SPIDER_BASKET = 0.19   # spider: R grip -> basket centre (props dyn_spider)
SPIDER_R = 0.05        # basket radius
SPIDER_L = 0.045       # second hand: distance along the handle ahead of the R grip
# tomato origin in the spider holder frame. The director makes an object 'in' a tool inherit the
# tool axes, so the bottom-origin tomato's up axis points along the handle (+Y): its centre is
# origin + TOM_CZ*Y. This slot puts the centre 13 mm above the basket floor, mid-basket.
SPIDER_SLOT = [0, round(0.19 - 0.026, 3), 0.013]
SPIDER_YAW = 20        # the spider points 20 deg to the left of straight ahead, held on the right side,
GRIP_DX = -0.020       # so its 6 cm handle butt passes beside the right flank, not through the chest
KNIFE_TIP = 0.0856     # chef's knife (props dyn_knife): grip -> tip
KNIFE_DROP = 0.018     # edge below the grip axis
KNIFE_L = -0.032       # socket_hand_L along the handle (behind the R grip)
BOARD_T = 0.042        # board top above the counter
HOLD_TOM = (0.0, -0.046, 0.058)   # root-space point between the hands when hugging a tomato (clear of chest and muzzle)

# ---------------------------------------------------------------------------------
FPS = L.FPS


def _gl(p):
    """Blender root-space point -> rat-local glTF axes (x left, y up, z forward) for event data"""
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


def F(x, fwd, z):
    """root-space point from (left, forward, up)"""
    return (x, -fwd, z)


def tool_at(grip, d, up=(0, 0, 1)):
    """tool channel value: grip position (root space) and tip direction d (root space)"""
    return tool_from_dir(grip, Vector(d).normalized(), Vector(up))


def tool_tip(grip_f, tip_f, up=(0, 0, 1)):
    """tool from a grip point and a tip point, both as F() tuples"""
    g, t = Vector(grip_f), Vector(tip_f)
    return tool_at(tuple(g), tuple(t - g), up)


def face(c, keys):
    """face shape keys: list of (frame, {name: v}, mode)"""
    out = []
    for k in keys:
        f, d, m = (tuple(k) + (None,))[:3]
        out.append((f, {"face." + n: v for n, v in d.items()}) + ((m,) if m else ()))
    c.poses(out)


def blink(c, f, dur=4, w=1.0):
    """a blink: closed at f, open by f+dur (both eyes, R a frame behind)"""
    c.poses([(f - 2, {"face.blink_L": 0.0}), (f, {"face.blink_L": w}, FAST), (f + dur, {"face.blink_L": 0.0}, EASE)])
    c.poses([(f - 1, {"face.blink_R": 0.0}), (f + 1, {"face.blink_R": w}, FAST), (f + dur + 1, {"face.blink_R": 0.0}, EASE)])


# =================================================================================
# score: paring knife in the right hand, left hand cupping the tomato's far side.
# Look, settle the hold, aim (tip hovers, a tiny adjust), stroke 1 drawn toward the body
# with a broken-tangent bite and a pull-through, lift, rotate the wrist a quarter turn, a
# breath, stroke 2 across, lift and lean back to check the X; a satisfied nod.
# One-shot per tomato. Station: tomato origin SCORE_FWD ahead on the counter.
# =================================================================================
SCORE_FWD = 0.060   # tomato origin ahead of the root (its near side clears the toes)
SCORE_HEAD = 48     # blade heading: the knife comes in from the right, under the face


def clip_score():
    N = 96
    c = Clip("score", N, loop=False)
    c.arm_mode = {"L": "ik", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=0)}
    c.tool_side, c.tool_name = "R", "paring_knife"
    top = Vector(F(0.0, SCORE_FWD, TOM_H))  # the blossom end, where the X goes
    A = 0.0115  # half-length of a score stroke

    def knife(tip_off, pitch, head=0.0, lift=0.0):
        """tip at top + tip_off (F space) + lift; blade pitched `pitch` deg below horizontal,
        heading `head` deg from straight ahead (+ = tip toward the rat's left, i.e. the knife
        comes in from the right)"""
        t = top + Vector(F(*tip_off)) + Vector((0, 0, lift))
        p, h = math.radians(pitch), math.radians(head)
        d = Vector(F(math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), -math.sin(p)))
        g = t - d * PARING_TIP
        return tool_at(tuple(g), tuple(d), (0, 0, 1))

    H = SCORE_HEAD
    ax = lambda u: (math.sin(math.radians(H)) * u, math.cos(math.radians(H)) * u, 0.0)  # along the blade heading
    c.poses([
        (0, {"tool": knife(ax(0.001), 31, H + 2, 0.012)}),
        (12, {"tool": knife(ax(0.004), 32, H, 0.010)}, EASE),
        (20, {"tool": knife(ax(A), 32, H, 0.006)}, EASE),
        (24, {"tool": knife(ax(A + 0.0015), 33, H, 0.0035)}, EASE),       # anticipation (tiny rise)
        (27, {"tool": knife(ax(A), 34, H, -0.0015)}, HIT),                # bite
        (37, {"tool": knife(ax(-A + 0.002), 33, H - 2, -0.002)}),                   # draw back along the blade (10 frames: it reads)
        (40, {"tool": knife(ax(-A + 0.002), 34, H - 4, 0.005)}),              # pull-through
        (46, {"tool": knife(ax(0.0), 31, H + 2, 0.012)}, EASE),        # lift clear: the left hand turns the tomato
        (51, {"tool": knife(ax(A), 32, H, 0.007)}, EASE),
        (54, {"tool": knife(ax(A + 0.0015), 33, H, 0.0035)}, EASE),
        (57, {"tool": knife(ax(A), 34, H, -0.0015)}, HIT),                # bite 2
        (67, {"tool": knife(ax(-A + 0.002), 33, H - 2, -0.002)}),
        (70, {"tool": knife(ax(-A + 0.002), 34, H - 4, 0.005)}),
        (78, {"tool": knife(ax(0.0), 28, H + 4, 0.015)}, EASE),
        (88, {"tool": knife(ax(0.001), 30, H + 3, 0.013)}, EASE),
        (96, {"tool": knife(ax(0.001), 31, H + 2, 0.012)}, EASE),
    ])
    # left hand on the tomato's top-left: settles, presses at each bite, gives it a quarter
    # turn between the strokes (slides around the top), then lifts off to let him look
    cup = Vector(F(0.029, SCORE_FWD - 0.017, TOM_CZ + 0.014))    # near-left shoulder of the tomato
    turn0 = Vector(F(0.020, SCORE_FWD - 0.004, TOM_CZ + 0.026))  # reached up over the top to turn it
    W = lambda p: W_of("L", tuple(p))
    c.poses([
        (0, {"arm.L": W(cup + Vector(F(0.006, -0.010, 0.016))), "hand.L": (-20, -30, -40), "curl.L": (20, 25, 30, 35)}, EASE),
        (10, {"arm.L": W(cup + Vector(F(0.001, 0, 0.003))), "hand.L": (-30, -40, -30), "curl.L": (30, 35, 40, 45)}, EASE),
        (14, {"arm.L": W(cup), "curl.L": (45, 50, 55, 60)}, EASE),
        (27, {"arm.L": W(cup + Vector((0, 0, -0.0012)))}, HIT),
        (40, {"arm.L": W(cup)}, EASE),
        (44, {"arm.L": W(turn0), "hand.L": (-30, -30, -10)}, EASE),
        (48, {"arm.L": W(cup + Vector(F(-0.004, -0.004, 0))), "hand.L": (-30, -40, -30)}, EASE),   # turn: drag toward the body
        (51, {"arm.L": W(cup)}, EASE),
        (57, {"arm.L": W(cup + Vector((0, 0, -0.0012)))}, HIT),
        (68, {"arm.L": W(cup), "curl.L": (45, 50, 55, 60)}, EASE),
        (78, {"arm.L": W(cup + Vector(F(0.004, -0.008, 0.012))), "curl.L": (30, 35, 40, 45)}, EASE),
        (96, {"arm.L": W(cup + Vector(F(0.006, -0.010, 0.016))), "hand.L": (-20, -30, -40), "curl.L": (20, 25, 30, 35)}, EASE),
    ])
    c.poses([(0, {"elbow.L": (1.0, 0.2, -0.6), "elbow.R": (-1.0, 0.4, -0.5), "curl.R": (70, 75, 80, 85)})])
    # body: hunched over the work, weight forward; lean in for each stroke, back to check
    hunch = {"hips.loc": (0.002, -0.006, CROUCH - 0.025), "hips": (16, 3, 4), "spine_01": (6, 1, 2), "spine_02": (4, 2, -3), "chest": (2, 3, -6), "neck": (-18, 4, 14), "head": (-22, 12, 16)}
    c.poses([
        (0, dict(hunch, **{"hips": (16, 2, 2), "head": (-24, 8, 12)}), EASE),
        (12, hunch, EASE),
        (24, dict(hunch, **{"hips.loc": (0.002, -0.0045, CROUCH - 0.0185)}), EASE),
        (27, dict(hunch, **{"hips.loc": (0.002, -0.009, CROUCH - 0.023), "hips": (21, 3, 4), "chest": (6, 3, -7), "head": (-18, 12, 14)}), HIT),   # leans into the bite
        (37, dict(hunch, **{"hips.loc": (0.002, -0.004, CROUCH - 0.020), "chest": (2, 3, -9), "head": (-20, 10, 10)})),   # head follows the blade
        (46, dict(hunch, **{"hips": (14, 1, 0), "hips.loc": (0.002, -0.003, CROUCH - 0.021), "head": (-26, 4, 4)}), EASE),
        (54, dict(hunch, **{"hips.loc": (0.002, -0.0045, CROUCH - 0.0185)}), EASE),
        (57, dict(hunch, **{"hips.loc": (0.002, -0.009, CROUCH - 0.023), "hips": (21, 3, 4), "chest": (6, 3, -7), "head": (-18, 12, 14)}), HIT),
        (67, dict(hunch, **{"hips.loc": (0.002, -0.004, CROUCH - 0.020), "chest": (2, 3, -9), "head": (-20, 10, 10)})),
        (72, dict(hunch, **{"hips.loc": (0.002, -0.004, CROUCH - 0.022), "chest": (-1, 3, -4)}), EASE),
        (80, {"hips.loc": (0.002, -0.002, CROUCH - 0.021), "hips": (12, 2, 2), "spine_01": (3, 1, 1), "spine_02": (1, 1, 1), "chest": (-3, 2, 2), "neck": (-20, 2, 6), "head": (-26, 14, 10)}, EASE),
        (85, {"head": (-16, 12, 10), "neck": (-16, 2, 6)}, EASE),   # nod
        (89, {"head": (-25, 12, 10), "neck": (-19, 2, 6)}, EASE),
        (96, dict(hunch, **{"hips": (16, 2, 2), "head": (-24, 8, 12)}), EASE),
    ])
    c.lags.update({"head": 1.5, "neck": 1.0, "chest": 0.6})
    st = {"foot.L": (0.004, 0.004, 0, 10, 0, 0), "foot.R": MF((0.003, 0.012, 0, 14, 0, 0))}
    c.poses([(0, st), (96, st)])
    c.poses([(0, {"tail": (-4, 8, 10, 14, 10, 24)}), (27, {"tail": (2, 4, 12, 8, 12, 18)}, FAST), (44, {"tail": (-4, -6, 10, -10, 10, -20)}), (57, {"tail": (2, -2, 12, -4, 12, -10)}, FAST), (80, {"tail": (-6, 8, 8, 14, 12, 30)}), (96, {"tail": (-4, 8, 10, 14, 10, 24)})])
    c.tail_lag = 2.2
    c.poses([(0, {"ear_01.L": (4, 0, -2), "ear_01.R": (4, 0, 2)}), (20, {"ear_01.L": (10, 0, -4), "ear_01.R": (8, 0, 4)}), (29, {"ear_01.L": (4, 0, -2), "ear_01.R": (6, 0, 2)}, EASE), (59, {"ear_01.L": (2, 0, -2), "ear_01.R": (4, 0, 2)}), (78, {"ear_01.L": (-6, 0, 4), "ear_01.R": (-4, 0, -4)}), (96, {"ear_01.L": (4, 0, -2), "ear_01.R": (4, 0, 2)})])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 3})
    c.poses([(0, {"jaw": (0, 0, 0)}), (22, {"jaw": (0, 0, 0)}), (25, {"jaw": (3, 0, 2)}), (64, {"jaw": (3, 0, 2)}), (70, {"jaw": (0, 0, 0)})])  # tongue-between-teeth concentration
    face(c, [
        (0, {"brow_down": 0.2, "brow_up": 0.0, "smile": 0.1, "mouth_open": 0.0, "cheek_puff": 0.0, "blink_L": 0.0, "blink_R": 0.0}, None),
        (14, {"brow_down": 0.55, "smile": 0.0}, EASE),
        (24, {"brow_down": 0.7, "cheek_puff": 0.35, "blink_L": 0.25, "blink_R": 0.2}, EASE),   # squint, holding breath
        (27, {"cheek_puff": 0.45}, FAST),
        (38, {"cheek_puff": 0.15, "blink_L": 0.1, "blink_R": 0.1}, EASE),
        (54, {"brow_down": 0.7, "cheek_puff": 0.4, "blink_L": 0.25, "blink_R": 0.2}, EASE),
        (66, {"cheek_puff": 0.0, "mouth_open": 0.2}, FAST),                                   # exhale
        (76, {"brow_down": 0.0, "brow_up": 0.45, "mouth_open": 0.0, "smile": 0.5, "blink_L": 0.0, "blink_R": 0.0}, EASE),
        (88, {"brow_up": 0.15, "smile": 0.35}, EASE),
        (96, {"brow_down": 0.2, "brow_up": 0.0, "smile": 0.1}, EASE),
    ])
    blink(c, 43, 4)
    blink(c, 90, 4)
    c.events += [(27, "contact", {"stroke": 1}), (57, "contact", {"stroke": 2}), (60, "scored", {})]
    c.extras["noBlink"] = [[0, 42 / FPS], [50 / FPS, 88 / FPS]]
    c.extras["station"] = dict(tomato=F(0, SCORE_FWD, 0), tomatoState="whole", stateAt={"scored": 60 / FPS})
    c.extras["scene"] = [dict(kind="tomato", at=F(0, SCORE_FWD, 0), states=[[0, "whole"], [60 / FPS, "scored"]])]
    c.extras["scene_check"] = [(F(0, SCORE_FWD, TOM_CZ), TOM_R - 0.004)]
    c.extras["zoom"] = 1.7
    return c


# =================================================================================
# Spider strainer helpers. The basket path is authored (where the food is), the grip is
# derived: grip = basket - SPIDER_BASKET * dir(pitch, heading). Roll tips the basket about
# the handle (+ = basket mouth turns toward the rat's left).
# =================================================================================
def spider_dir(pitch, head):
    p, h = math.radians(pitch), math.radians(head)
    return Vector(F(math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), -math.sin(p)))


def spider_track(c, keys, lags=None):
    """keys: (frame, basket F-tuple, pitch, heading, roll[, mode]). Writes 'tool' and stores
    the basket curve as c.basket (for checks / extras)."""
    kk = [(k[0], tuple(k[1]) + (k[2], k[3], k[4])) + ((k[5],) if len(k) > 5 else ()) for k in keys]
    cur = Curve(kk, c.length if c.loop else None)
    c.basket = cur

    def tool(fr):
        bx, by, bz, pitch, head, roll = cur(fr)
        d = spider_dir(pitch, head)
        g = Vector((bx, by, bz)) - d * SPIDER_BASKET
        up = Vector((0, 0, 1))
        up = (up - d * up.dot(d)).normalized()
        up = Quaternion(d, math.radians(-roll)) @ up
        return tool_at(tuple(g), tuple(d), tuple(up))

    c.fn("tool", tool)


def spider_grips(c, l_ahead=SPIDER_L):
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.arm_space = {"L": "chest", "R": "chest"}
    # R overhand at the grip origin (roll 0 = same frame as the carried rest pose: no pop at
    # clip boundaries); L hand further along the handle toward the basket, palm up (supporting)
    c.grips = {"R": dict(offset=(0, 0, 0), roll=0), "L": dict(offset=(0, -l_ahead, 0), roll=180)}
    c.tool_side, c.tool_name = "R", "spider"


# =================================================================================
# dip: on the blanch step beside the pot (step top = clip ground). Arrive with the basket
# hovering over the near rim; peer in, lower it into the boil (event 'lower' as it breaks the
# water), steam hits: flinch, face turned away, eyes squeezed. The 30 s hold is a moving hold:
# a slow swirl of the basket, weight drifting, the left hand lets go to fan the steam away,
# regrips; a second flinch at a big bubble. Then anticipation, lift out (event 'lift' as it
# clears the water), tilt to drain and two little shakes: drip, drip.
# =================================================================================
STEP_H = 0.128                         # blanch step top above the burner grate (request: stand_blancher)
GRIP_DZ = STEP_H - 0.105               # grip keys were authored for a 0.105 step
POT_R, POT_HT, POT_WATER = 0.112, 0.1705, 0.125   # props pot: radius, rim, full water (above the grate)
POT_D = 0.175                          # pot centre from the rat root (horizontal): toes 4 cm off the wall
POT_HEAD = 4                           # pot direction (the spider is yawed 10 deg further left, see clip_dip)
RIM_Z = POT_HT - STEP_H                # rim above the rat's feet
WATER_Z = POT_WATER - STEP_H


def _pot_pt(dist, z, dx=0.0):
    """point at `dist` along the pot heading (+dx to the left of that line), height z"""
    h = math.radians(POT_HEAD)
    return F(math.sin(h) * dist + math.cos(h) * dx, math.cos(h) * dist - math.sin(h) * dx, z)


def clip_dip():
    N = 216
    c = Clip("dip", N, loop=False)
    spider_grips(c)
    H = POT_HEAD + 10                    # tool heading: with the grip on the right, the basket lands mid-pot
    G = lambda x, f, z, pitch, head=H, roll=0.0: tuple(Vector(F(x + GRIP_DX, f, z - GRIP_DZ)) + spider_dir(pitch, head) * SPIDER_BASKET)
    g0 = (-0.008, 0.034, 0.100)          # grip, chest high on the right; the pitch does the lowering
    keys = [
        (0, G(*g0, -4), -4, H, 0),                                         # basket up over the far side
        (10, G(-0.008, 0.030, 0.104, -9), -9, H, 0, EASE),                  # anticipation: a touch up/back
        (24, G(-0.010, 0.038, 0.098, 18), 18, H, 0),
        (32, G(-0.010, 0.040, 0.104, 33), 33, H, 0),
        (36, G(-0.010, 0.040, 0.103, 38), 38, H, 0, FAST),                  # breaks the water
        (44, G(-0.010, 0.039, 0.113, 43), 43, H, 0, EASE),
        (50, G(-0.009, 0.032, 0.116, 43.5), 43.5, H, 0, EASE),              # settles as he recoils
    ]
    # moving hold: a slow lopsided swirl of the grip (the basket circles in the water)
    sw = [(0.006, 0.0, 0.0), (0.0, 0.005, 0.002), (-0.006, 0.0, 0.0), (0.0, -0.004, -0.002)]
    f = 60
    for loop in range(2):
        for i, (dx, df, dz) in enumerate(sw):
            if f < 148 and not (40 <= f <= 54 or 124 <= f <= 138):
                keys.append((f, G(-0.009 + dx, 0.032 + df, 0.116 + dz, 43 + df * 300, H + dx * 900), 43 + df * 300, H + dx * 900, 0))
            f += 13 + (i % 2) * 4
    keys += [
        (156, G(-0.009, 0.032, 0.116, 43.5), 43.5, H, 0, EASE),
        (162, G(-0.010, 0.039, 0.112, 45), 45, H, 0, EASE),                 # anticipation: dip
        (172, G(-0.010, 0.038, 0.099, 30), 30, H, 0, FAST),                  # lift (event at 168)
        (180, G(-0.009, 0.034, 0.103, 10), 10, H, 14, EASE),                 # up and over, tilt to drain
        (186, G(-0.009, 0.034, 0.102, 6), 6, H, 20),
        (189, G(-0.009, 0.034, 0.106, 2), 2, H, 10, FAST),                   # shake 1
        (192, G(-0.009, 0.034, 0.102, 6), 6, H, 18),
        (195, G(-0.009, 0.034, 0.105, 3), 3, H, 8, FAST),                    # shake 2
        (204, G(-0.008, 0.033, 0.101, -2), -2, H, 0, EASE),
        (216, G(*g0, -4), -4, H, 0, EASE),
    ]
    # flinches: the spider jerks back with the body (the basket lifts a little in the water)
    keys += [(128, G(-0.006, 0.026, 0.121, 39), 39, H, 0, FAST), (136, G(-0.008, 0.030, 0.118, 42), 42, H, 0, EASE)]
    keys = [k for k in keys if k[0] != 44] + [(44, G(-0.006, 0.027, 0.120, 39), 39, H, 0, FAST)]
    keys.sort(key=lambda k: k[0])
    spider_track(c, keys)
    # one-handed: the spider is light; the free left hand acts -- balances, shields the face from
    # the steam, fans it away, flaps the drips off at the end
    c.arm_mode["L"] = "ik"
    bal = add(ARM_HANG, (0.002, -0.006, 0.008))          # chest space offsets from the rest hand head
    shield = (-0.040, -0.022, 0.031)      # back of the hand up in front of the face
    fanA, fanB = (-0.022, -0.026, 0.030), (-0.044, -0.012, 0.024)   # waving the steam away
    c.poses([
        (0, {"arm.L": bal, "hand.L": (0, 60, -20)}, EASE),
        (22, {"arm.L": add(bal, (0.002, 0.004, 0.004)), "hand.L": (0, 50, -10)}, EASE),
        (36, {"arm.L": add(shield, (0.010, 0.004, -0.014)), "hand.L": (-60, 20, 60)}, EASE),
        (44, {"arm.L": shield, "hand.L": (-85, 30, 90)}, FAST),              # beat 1: shields his face
        (62, {"arm.L": add(shield, (0.002, 0.002, -0.003))}, EASE),
        (70, {"arm.L": fanA, "hand.L": (-60, 10, 40)}, EASE),               # beat 2: fans the steam away
        (75, {"arm.L": fanB, "hand.L": (-70, 40, 70)}, FAST),
        (80, {"arm.L": fanA, "hand.L": (-60, 0, 30)}, FAST),
        (85, {"arm.L": fanB, "hand.L": (-70, 40, 70)}, FAST),
        (90, {"arm.L": fanA, "hand.L": (-60, 0, 30)}, FAST),
        (96, {"arm.L": fanB, "hand.L": (-70, 40, 70)}, FAST),
        (106, {"arm.L": add(bal, (-0.006, -0.006, 0.014)), "hand.L": (-10, 50, -10)}, EASE),   # beat 3: hand on hip, waits
        (124, {"arm.L": add(bal, (-0.006, -0.006, 0.014))}),
        (128, {"arm.L": shield, "hand.L": (-85, 30, 90)}, FAST),             # flinch 2
        (142, {"arm.L": add(shield, (0.010, 0.006, -0.012)), "hand.L": (-60, 30, 60)}, EASE),
        (158, {"arm.L": bal, "hand.L": (0, 60, -20)}, EASE),
        (172, {"arm.L": add(bal, (0.0, 0.004, 0.010)), "hand.L": (0, 40, -40)}, FAST),     # counterbalance the lift
        (182, {"arm.L": add(bal, (0.0, 0.0, 0.002))}, EASE),
        (216, {"arm.L": bal, "hand.L": (0, 60, -20)}, EASE),
    ])
    c.poses([(0, {"curl.L": (30, 35, 40, 45), "curl.R": (72, 78, 82, 86), "elbow.L": (1.0, 0.2, -0.6), "elbow.R": (-1.0, 0.5, -0.6)}),
             (30, {"curl.L": (30, 35, 40, 45)}), (42, {"curl.L": (5, 5, 10, 15)}, FAST), (150, {"curl.L": (10, 10, 15, 20)}), (166, {"curl.L": (40, 45, 50, 55)}, EASE)])
    # body: lean in to lower, recoil from the steam (lean back, face away), moving hold, lean in to lift
    lean = {"hips.loc": (0.002, -0.002, CROUCH - 0.008), "hips": (10, 2, -6), "spine_01": (4, 1, -2), "spine_02": (2, 1, -3), "chest": (0, 2, -4), "neck": (-14, 2, 16), "head": (-14, 10, 20)}
    back = {"hips.loc": (0.003, 0.0, CROUCH - 0.006), "hips": (8, 4, -4), "spine_01": (0, 2, 0), "spine_02": (-2, 2, 0), "chest": (-6, 4, -2), "neck": (-22, 4, 24), "head": (-26, 14, 30)}
    ready = {"hips.loc": (0.001, 0.0, CROUCH - 0.004), "hips": (8, 1, -4), "spine_01": (3, 0, -2), "spine_02": (1, 0, -2), "chest": (-1, 1, -3), "neck": (-16, 2, 10), "head": (-20, 8, 14)}
    c.poses([
        (0, ready, EASE),
        (10, dict(ready, **{"hips.loc": (0.001, 0.002, CROUCH - 0.002), "head": (-24, 8, 16)}), EASE),
        (30, dict(lean, **{"head": (-6, 12, 18), "neck": (-12, 2, 14)}), EASE),            # peers over the rim, past his hand
        (40, dict(lean, **{"head": (-8, 12, 18)})),
        (44, dict(back, **{"hips.loc": (0.004, 0.004, CROUCH - 0.011), "hips": (3, 6, 0), "chest": (-10, 6, 2), "head": (-36, 22, 46), "neck": (-26, 8, 28)}), FAST),        # steam! whole-body recoil, face turned away
        (52, back, EASE),
        (70, dict(back, **{"hips.loc": (0.002, -0.001, CROUCH - 0.009), "hips": (8, 4, -4), "chest": (-6, 4, -3), "head": (-24, 14, 30)}), EASE),     # weight onto the left foot
        (86, dict(back, **{"hips.loc": (0.005, 0.002, CROUCH - 0.006), "chest": (-4, 5, 8)}), EASE),                                       # breath in
        (100, dict(back, **{"hips.loc": (-0.002, 0.004, CROUCH - 0.010), "hips": (10, -2, -6), "chest": (-3, 0, 2), "head": (-18, 4, 10)}), EASE),   # back onto the right: peeks at the pot
        (112, dict(back, **{"hips.loc": (-0.001, 0.003, CROUCH - 0.007), "chest": (-6, 1, 4), "head": (-16, 2, 4)}), EASE),
        (124, dict(back, **{"hips.loc": (0.003, 0.002, CROUCH - 0.008), "head": (-14, 2, 2)}), EASE),
        (128, dict(back, **{"hips.loc": (0.004, 0.004, CROUCH - 0.011), "hips": (3, 6, 0), "chest": (-11, 6, 2), "head": (-38, 22, 46), "neck": (-28, 8, 28)}), FAST),   # bubble pops: flinch 2
        (136, back, EASE),
        (156, back, EASE),
        (164, dict(lean, **{"hips.loc": (0.002, -0.003, CROUCH - 0.012)}), EASE),       # anticipation: sink
        (172, dict(lean, **{"hips.loc": (0.001, 0.003, CROUCH - 0.004), "hips": (5, 2, -8), "chest": (-6, 1, -5), "head": (-20, 10, 16)}), FAST),   # leans back against the wet load
        (182, dict(ready, **{"head": (-16, 6, 6), "neck": (-14, 2, 4)}), EASE),          # looks at the tomato: done?
        (196, dict(ready, **{"head": (-18, 8, 8)}), EASE),
        (206, dict(ready, **{"hips.loc": (0.001, 0.001, CROUCH - 0.006), "chest": (1, 1, -3)}), EASE),   # settle
        (216, ready, EASE),
    ])
    c.lags.update({"head": 1.6, "neck": 1.0, "chest": 0.6})
    st = {"foot.L": (0.003, 0.004, 0, 8, 0, 0), "foot.R": MF((0.004, -0.004, 0, 18, 0, 0))}
    tap = lambda r: {"foot.L": (0.003, 0.004, 0, 8, r, 0)}
    c.poses([(0, st), (40, st), (44, tap(10), FAST), (60, tap(0), EASE), (106, tap(0)), (109, tap(-32), FAST), (112, tap(0), HIT), (115, tap(-32), FAST), (118, tap(0), HIT), (121, tap(-28), FAST), (124, tap(0), HIT), (216, st)])
    c.poses([(0, {"tail": (-4, 6, 10, 12, 10, 24)}), (36, {"tail": (4, -4, 14, -8, 12, -16)}), (44, {"tail": (18, 12, 28, 24, 26, 50)}, FAST), (60, {"tail": (-4, 8, 10, 16, 10, 30)}),
             (100, {"tail": (-4, -6, 10, -10, 10, -20)}, EASE), (128, {"tail": (16, 10, 24, 20, 22, 44)}, FAST), (146, {"tail": (-4, 6, 10, 12, 10, 24)}), (172, {"tail": (8, -6, 16, -12, 14, -24)}, FAST), (216, {"tail": (-4, 6, 10, 12, 10, 24)})])
    c.tail_lag = 2.0
    ear0 = {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0), "ear_02.L": (0, 0, 0), "ear_02.R": (0, 0, 0)}
    earback = {"ear_01.L": (-28, 0, 10), "ear_01.R": (-30, 0, -10), "ear_02.L": (-18, 0, 0), "ear_02.R": (-20, 0, 0)}
    c.poses([(0, ear0), (30, {"ear_01.L": (10, 0, -4), "ear_01.R": (12, 0, 4)}), (44, earback, FAST), (64, {"ear_01.L": (-10, 0, 4), "ear_01.R": (-12, 0, -4), "ear_02.L": (-6, 0, 0), "ear_02.R": (-6, 0, 0)}, EASE),
             (126, {"ear_01.L": (-8, 0, 4), "ear_01.R": (-8, 0, -4)}), (128, earback, FAST), (150, {"ear_01.L": (-6, 0, 2), "ear_01.R": (-6, 0, -2), "ear_02.L": (-3, 0, 0), "ear_02.R": (-3, 0, 0)}, EASE),
             (182, {"ear_01.L": (10, 0, -4), "ear_01.R": (8, 0, 4), "ear_02.L": (4, 0, 0), "ear_02.R": (4, 0, 0)}), (216, ear0, EASE)])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.5, "ear_02.L": 2.5, "ear_02.R": 3.5})
    w0 = {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}
    c.poses([(0, w0), (42, w0), (45, {"whiskers.L": (12, 0, -8), "whiskers.R": (12, 0, 8), "nose": (8, 0, 0)}, FAST), (60, w0, EASE), (127, w0), (130, {"whiskers.L": (12, 0, -8), "whiskers.R": (12, 0, 8), "nose": (8, 0, 0)}, FAST), (146, w0, EASE)])
    face(c, [
        (0, {"brow_up": 0.15, "brow_down": 0.0, "smile": 0.2, "mouth_open": 0.0, "cheek_puff": 0.0, "blink_L": 0.0, "blink_R": 0.0, "brow_angry": 0.0}, None),
        (24, {"brow_up": 0.0, "brow_down": 0.45, "smile": 0.0}, EASE),
        (40, {"brow_down": 0.5}),
        (44, {"brow_down": 0.9, "blink_L": 0.95, "blink_R": 0.9, "mouth_open": 0.35, "cheek_puff": 0.0}, FAST),   # squeeze
        (56, {"blink_L": 0.55, "blink_R": 0.6, "mouth_open": 0.1, "brow_down": 0.6}, EASE),
        (72, {"blink_L": 0.4, "blink_R": 0.45, "cheek_puff": 0.5}, EASE),     # puffing at the steam
        (100, {"cheek_puff": 0.6}),
        (112, {"cheek_puff": 0.0, "blink_L": 0.3, "blink_R": 0.35}, EASE),
        (126, {"brow_down": 0.5, "blink_L": 0.3, "blink_R": 0.35}),
        (128, {"brow_down": 0.9, "blink_L": 1.0, "blink_R": 0.95, "mouth_open": 0.4}, FAST),
        (140, {"blink_L": 0.4, "blink_R": 0.45, "mouth_open": 0.05, "brow_down": 0.55}, EASE),
        (162, {"brow_down": 0.7, "cheek_puff": 0.3}, EASE),
        (172, {"cheek_puff": 0.0, "mouth_open": 0.15}, FAST),
        (184, {"brow_down": 0.0, "brow_up": 0.4, "blink_L": 0.0, "blink_R": 0.0, "smile": 0.45, "mouth_open": 0.0}, EASE),
        (216, {"brow_up": 0.15, "smile": 0.2}, EASE),
    ])
    blink(c, 200, 4)
    c.events += [(36, "lower", {}), (44, "flinch", {}), (128, "flinch", {}), (168, "lift", {}), (189, "drip", {}), (195, "drip", {})]
    c.extras["noBlink"] = [[40 / FPS, 190 / FPS]]
    c.extras["ground"] = -STEP_H        # preview: counter plane at the grate; feet on the step top (0)
    c.extras["feet"] = 0.0
    c.extras["focus"] = F(-0.03, 0.08, 0.03)
    pot = _pot_pt(POT_D, -STEP_H)
    c.extras["station"] = dict(stepH=STEP_H, potDist=POT_D, potHeading=POT_HEAD, basketSlot=SPIDER_SLOT)
    c.extras["scene"] = [dict(kind="pot", at=pot, r=POT_R, h=POT_HT, water=POT_WATER),
                         dict(kind="can", at=(0, 0.012, -STEP_H), r=0.042, h=STEP_H, color="#9aa3ab"),
                         dict(kind="box", at=(0, 0, -STEP_H - 0.004), size=[0.5, 0.004, 0.5], color="#2a2a2c"),
                         dict(kind="tomato", at=(0, 0, 0), states=[[0, "scored"], [170 / FPS, "blanched"]], path=[[0, 99, "tool", SPIDER_SLOT]])]
    potc = Vector(pot)
    c.extras["scene_check"] = [(tuple(potc + Vector((0, 0, POT_HT))), 0.0)]  # rim centre (info only)
    c.extras["zoom"] = 1.15
    return c


# =================================================================================
# Counter-level spider clips (rat on the counter). Shared: one-handed spider in R, the free
# left hand balances and gestures.
# =================================================================================
def _spider_body(c, base, lean_keys):
    c.poses([(0, base, EASE)] + lean_keys)
    c.lags.update({"head": 1.6, "neck": 1.0, "chest": 0.6})


def _free_left(c, keys):
    c.arm_mode["L"] = "ik"
    c.poses(keys)


# scoop: the scored tomato sits on the counter SCOOP_FWD ahead. Lower the basket edge to the
# counter just short of it, push it under (the tomato rolls in: event 'scoop'), a little tilt
# back so it settles in the cup, lift to a carry. Left hand flicks the tomato in at the end.
SCOOP_FWD = 0.205      # tomato origin ahead of the rat (basket centre lands there)


def _scoop_tom(c):
    b = c.basket(38)
    return (round(b[0], 4), round(b[1], 4), 0.0)


def clip_scoop():
    N = 72
    c = Clip("scoop", N, loop=False)
    spider_grips(c)
    c.arm_mode["L"] = "ik"
    G = lambda x, f, z, pitch, head=0.0, roll=0.0: (tuple(Vector(F(x + GRIP_DX, f, z)) + spider_dir(pitch, head + SPIDER_YAW) * SPIDER_BASKET), pitch, head + SPIDER_YAW, roll)
    B = lambda f, z, pitch: (F(-0.006 + GRIP_DX + SPIDER_BASKET * math.cos(math.radians(pitch)) * math.sin(math.radians(SPIDER_YAW)), f, z), pitch, SPIDER_YAW, 0.0)
    keys = [
        (0,) + G(-0.006, 0.034, 0.084, 3),                 # the carry pose (same as dip_ice)
        (12,) + G(-0.006, 0.030, 0.090, -2) + (EASE,),      # anticipation: up
        (24,) + B(SCOOP_FWD - 0.008, 0.021, 24),         # basket edge down, short of it
        (28,) + B(SCOOP_FWD - 0.007, 0.0135, 23.5) + (HIT,),  # touches down
        (36,) + B(SCOOP_FWD - 0.001, 0.0125, 22) + (FAST,),  # flattens and pushes under: it rolls in
        (40,) + B(SCOOP_FWD + 0.002, 0.012, 21),
        (48,) + B(SCOOP_FWD + 0.004, 0.024, 15) + (EASE,),  # tilt back: settles in the cup
        (58,) + G(-0.006, 0.034, 0.086, 6),
        (66,) + G(-0.006, 0.033, 0.085, 2) + (EASE,),
        (72,) + G(-0.006, 0.034, 0.084, 3) + (EASE,),
    ]
    spider_track(c, [(k[0], k[1], k[2], k[3], k[4]) + tuple(k[5:]) for k in keys])
    bal = add(ARM_HANG, (0.002, -0.006, 0.008))
    _free_left(c, [(0, {"arm.L": bal, "hand.L": (0, 60, -20)}, EASE), (22, {"arm.L": add(bal, (0.004, -0.008, 0.004)), "hand.L": (-20, 40, -40)}, EASE),
                   (36, {"arm.L": add(bal, (0.010, -0.004, 0.012)), "hand.L": (-30, 30, -50)}, FAST), (48, {"arm.L": add(bal, (0.004, -0.006, 0.006))}, EASE), (72, {"arm.L": bal, "hand.L": (0, 60, -20)}, EASE)])
    c.poses([(0, {"curl.L": (30, 35, 40, 45), "curl.R": (72, 78, 82, 86), "elbow.L": (1.0, 0.2, -0.6), "elbow.R": (-1.0, 0.5, -0.6)})])
    stand = {"hips.loc": (0.001, 0.0, CROUCH - 0.004), "hips": (6, 1, -2), "spine_01": (2, 0, -1), "spine_02": (1, 0, -1), "chest": (-1, 1, -2), "neck": (-14, 2, 10), "head": (-18, 8, 12)}
    push = {"hips.loc": (0.0, -0.002, CROUCH - 0.010), "hips": (7, 1, -4), "spine_01": (3, 0, -2), "spine_02": (2, 0, -2), "chest": (0, 1, -3), "neck": (-18, 4, 16), "head": (-20, 12, 18)}
    _spider_body(c, stand, [
        (6, dict(stand, **{"head": (-12, 4, 2), "neck": (-12, 2, 4)}), EASE),     # eyes on the tomato first
        (12, dict(stand, **{"hips.loc": (0.001, 0.003, CROUCH - 0.002), "chest": (-4, 1, -2), "head": (-12, 4, 2)}), EASE),
        (26, push, EASE),
        (28, dict(push, **{"hips.loc": (0.0, -0.005, CROUCH - 0.014)}), HIT),
        (36, dict(push, **{"hips.loc": (0.0, -0.004, CROUCH - 0.012), "hips": (8, 1, -4), "head": (-22, 14, 22)}), FAST),
        (42, dict(push, **{"hips.loc": (0.0, -0.002, CROUCH - 0.016), "head": (-16, 10, 10)}), EASE),   # the load arrives: a hitch, knees give
        (48, dict(push, **{"hips.loc": (0.0, -0.001, CROUCH - 0.013), "head": (-18, 10, 12)}), EASE),   # checks it's in
        (56, dict(stand, **{"hips.loc": (0.001, 0.007, CROUCH - 0.008), "hips": (0, 1, -2), "chest": (-8, 1, -2), "head": (-14, 6, 6)}), FAST),   # lifts, leaning back against the lever
        (64, dict(stand, **{"hips.loc": (0.001, 0.003, CROUCH - 0.006), "chest": (-4, 1, -2)}), EASE),
        (72, stand, EASE),
    ])
    st = {"foot.L": (0.003, 0.004, 0, 8, 0, 0), "foot.R": MF((0.004, 0.006, 0, 14, 0, 0))}
    c.poses([(0, st), (24, st), (30, {"foot.R": MF((0.004, 0.006, 0, 14, 10, -4))}, EASE), (40, {"foot.R": MF((0.004, 0.006, 0, 14, 0, 0))}, EASE), (72, st)])
    c.poses([(0, {"tail": (-4, 6, 10, 12, 10, 24)}), (28, {"tail": (8, -4, 16, -8, 14, -16)}, FAST), (44, {"tail": (-4, 8, 10, 16, 10, 30)}), (72, {"tail": (-4, 6, 10, 12, 10, 24)})])
    c.tail_lag = 2.0
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (28, {"ear_01.L": (14, 0, -4), "ear_01.R": (12, 0, 4)}, FAST), (50, {"ear_01.L": (4, 0, -2), "ear_01.R": (2, 0, 2)}), (72, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.5})
    face(c, [(0, {"brow_down": 0.1, "smile": 0.2, "cheek_puff": 0.0, "brow_up": 0.0}), (24, {"brow_down": 0.5, "smile": 0.0, "cheek_puff": 0.3}, EASE),
             (36, {"cheek_puff": 0.5}, FAST), (48, {"brow_down": 0.0, "brow_up": 0.4, "smile": 0.5, "cheek_puff": 0.0}, EASE), (72, {"brow_up": 0.1, "smile": 0.3}, EASE)])
    blink(c, 52, 4)
    c.events += [(28, "contact", {}), (34, "scoop", {})]
    c.extras["station"] = dict(tomato=_scoop_tom(c), basketSlot=SPIDER_SLOT)
    c.extras["focus"] = F(-0.0, 0.10, 0.05)
    c.extras["scene"] = [dict(kind="tomato", at=_scoop_tom(c), states=[[0, "scored"]], path=[[34 / FPS, 99, "tool", SPIDER_SLOT]])]
    c.extras["zoom"] = 1.05
    c.extras["focus"] = F(0.02, 0.11, 0.05)
    return c


# dip_ice: standing at the ice bath (counter level). Lower the basket in over the rim, shock it
# (a jiggle in the ice water: brr), lift out, swing right and tip the tomato onto the counter
# beside the bowl (event 'release'), a little tap of the basket to free it.
ICE_R, ICE_RIM, ICE_WATER = 0.104, 0.076, 0.050
ICE_D = 0.165           # bowl centre distance from the rat
ICE_HEAD = SPIDER_YAW   # bowl direction (deg left of straight ahead): where the yawed spider points
TIP_HEAD = 68           # (+SPIDER_YAW) the tomato is tipped out to the rat's left (lands at extras.station.tipAt)


def _ice_bowl():
    h = math.radians(ICE_HEAD)
    return F(math.sin(h) * ICE_D, math.cos(h) * ICE_D, 0.0)


def clip_dip_ice():
    N = 120
    c = Clip("dip_ice", N, loop=False)
    spider_grips(c)
    c.arm_mode["L"] = "ik"
    G = lambda x, f, z, pitch, head=0.0, roll=0.0: (tuple(Vector(F(x + GRIP_DX, f, z)) + spider_dir(pitch, head + SPIDER_YAW) * SPIDER_BASKET), pitch, head + SPIDER_YAW, roll)
    tip_d = spider_dir(8, TIP_HEAD)
    keys = [
        (0,) + G(-0.006, 0.034, 0.084, 3),
        (8,) + G(-0.006, 0.030, 0.090, -2) + (EASE,),          # anticipation
        (18,) + G(-0.006, 0.036, 0.098, 16),
        (24,) + G(-0.006, 0.036, 0.099, 24) + (FAST,),         # in the water
        (30,) + G(-0.006, 0.035, 0.099, 26.5) + (EASE,),
        (34,) + G(-0.002, 0.036, 0.099, 26, 4),                # jiggle (shock): brr
        (37,) + G(-0.010, 0.035, 0.099, 26.5, -4),
        (40,) + G(-0.003, 0.036, 0.099, 26, 3),
        (43,) + G(-0.009, 0.035, 0.099, 26.5, -3),
        (50,) + G(-0.006, 0.035, 0.099, 26.5) + (EASE,),
        (58,) + G(-0.006, 0.036, 0.097, 27.5) + (EASE,),        # anticipation: dip
        (66,) + G(-0.006, 0.034, 0.096, 10) + (FAST,),           # lift out (event 64)
        (78,) + G(-0.012, 0.030, 0.082, 8, TIP_HEAD - 16),       # swing to the right
        (86,) + G(-0.010, 0.030, 0.078, 10, TIP_HEAD, 0),
        (92,) + G(-0.010, 0.030, 0.076, 12, TIP_HEAD, 70) + (FAST,),   # tip out (event 91)
        (96,) + G(-0.010, 0.030, 0.080, 10, TIP_HEAD, 60),
        (99,) + G(-0.010, 0.030, 0.075, 12, TIP_HEAD, 66) + (HIT,),    # tap
        (108,) + G(-0.008, 0.032, 0.082, 6, 24, 0) + (EASE,),
        (120,) + G(-0.006, 0.034, 0.084, 3) + (EASE,),
    ]
    spider_track(c, keys)
    bal = add(ARM_HANG, (0.002, -0.006, 0.008))
    _free_left(c, [(0, {"arm.L": bal, "hand.L": (0, 60, -20)}, EASE), (30, {"arm.L": add(bal, (0.004, -0.004, 0.008)), "hand.L": (-20, 40, -30)}, EASE),
                   (36, {"arm.L": add(bal, (-0.004, -0.010, 0.014)), "hand.L": (-40, 20, 20)}, FAST),   # hugs himself: cold!
                   (46, {"arm.L": add(bal, (-0.004, -0.010, 0.012))}, EASE), (66, {"arm.L": add(bal, (0.010, 0.0, 0.010)), "hand.L": (0, 40, -40)}, FAST),
                   (92, {"arm.L": add(bal, (0.012, 0.004, 0.008))}, EASE), (120, {"arm.L": bal, "hand.L": (0, 60, -20)}, EASE)])
    c.poses([(0, {"curl.L": (30, 35, 40, 45), "curl.R": (72, 78, 82, 86), "elbow.L": (1.0, 0.2, -0.6), "elbow.R": (-1.0, 0.5, -0.6)}), (34, {"curl.L": (60, 65, 70, 70)}), (50, {"curl.L": (30, 35, 40, 45)}, EASE)])
    stand = {"hips.loc": (0.001, 0.0, CROUCH - 0.004), "hips": (6, 1, -2), "spine_01": (2, 0, -1), "spine_02": (1, 0, -1), "chest": (-1, 1, -2), "neck": (-16, 2, 10), "head": (-20, 8, 12)}
    turnR = {"hips.loc": (0.003, 0.0, CROUCH - 0.006), "hips": (8, 2, 14), "spine_01": (3, 1, 7), "spine_02": (2, 1, 7), "chest": (0, 2, 9), "neck": (-14, 2, 8), "head": (-16, 4, 12)}   # turned LEFT toward the tip
    _spider_body(c, stand, [
        (8, dict(stand, **{"hips.loc": (0.001, 0.003, CROUCH - 0.002)}), EASE),
        (24, dict(stand, **{"hips.loc": (0.001, -0.002, CROUCH - 0.008), "hips": (10, 1, -2)}), FAST),
        (33, dict(stand, **{"hips.loc": (0.001, 0.0, CROUCH - 0.009), "chest": (4, 2, 0), "head": (-14, 14, 18), "neck": (-10, 2, 8)}), FAST),   # brr! hunches
        (35, dict(stand, **{"hips.loc": (0.002, 0.0, CROUCH - 0.009), "hips": (8, 3, 4), "chest": (4, 4, 5), "head": (-14, 18, 22), "neck": (-10, 2, 8)})),   # shiver
        (37, dict(stand, **{"hips.loc": (0.000, 0.0, CROUCH - 0.009), "hips": (8, -1, -3), "chest": (4, 0, -4), "head": (-14, 10, 14), "neck": (-10, 2, 8)})),
        (39, dict(stand, **{"hips.loc": (0.002, 0.0, CROUCH - 0.009), "hips": (8, 3, 4), "chest": (4, 4, 5), "head": (-14, 18, 22), "neck": (-10, 2, 8)})),
        (41, dict(stand, **{"hips.loc": (0.000, 0.0, CROUCH - 0.009), "hips": (8, -1, -3), "chest": (4, 0, -4), "head": (-14, 10, 14), "neck": (-10, 2, 8)})),
        (44, dict(stand, **{"hips.loc": (0.001, 0.0, CROUCH - 0.008), "chest": (3, 2, 1), "head": (-16, 14, 18), "neck": (-12, 2, 8)})),
        (50, stand, EASE),
        (58, dict(stand, **{"hips.loc": (0.001, -0.002, CROUCH - 0.010)}), EASE),
        (66, dict(stand, **{"hips.loc": (0.001, 0.002, CROUCH - 0.002), "chest": (-4, 1, -2)}), FAST),
        (84, turnR, EASE),
        (92, dict(turnR, **{"hips.loc": (-0.004, -0.002, CROUCH - 0.009)}), FAST),
        (99, dict(turnR, **{"head": (-8, -2, -12)}), EASE),     # watches it land
        (120, stand, EASE),
    ])
    st = {"foot.L": (0.003, 0.004, 0, 8, 0, 0), "foot.R": MF((0.004, 0.0, 0, 16, 0, 0))}
    c.poses([(0, st), (78, st), (86, {"foot.L": (0.003, 0.004, 0, 8, 10, -4)}, EASE), (106, {"foot.L": (0.003, 0.004, 0, 8, 0, 0)}, EASE), (120, st)])
    c.poses([(0, {"tail": (-4, 6, 10, 12, 10, 24)}), (36, {"tail": (6, 4, 14, 8, 16, 30)}, FAST), (40, {"tail": (4, -4, 12, -6, 12, -20)}), (66, {"tail": (8, 0, 16, 0, 14, 0)}, FAST), (92, {"tail": (-4, 14, 10, 24, 10, 40)}, FAST), (120, {"tail": (-4, 6, 10, 12, 10, 24)})])
    c.tail_lag = 2.0
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (34, {"ear_01.L": (-16, 0, 6), "ear_01.R": (-14, 0, -6)}, FAST), (37, {"ear_01.L": (-8, 0, 2), "ear_01.R": (-6, 0, -2)}), (40, {"ear_01.L": (-16, 0, 6), "ear_01.R": (-14, 0, -6)}),
             (60, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE), (92, {"ear_01.L": (12, 0, -4), "ear_01.R": (14, 0, 4)}, FAST), (120, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.5})
    face(c, [(0, {"smile": 0.25, "brow_up": 0.1, "brow_down": 0.0, "mouth_open": 0.0, "cheek_puff": 0.0, "blink_L": 0.0, "blink_R": 0.0}), (24, {"brow_down": 0.3, "smile": 0.1}, EASE),
             (34, {"blink_L": 0.7, "blink_R": 0.75, "mouth_open": 0.25, "brow_up": 0.6, "brow_down": 0.0, "smile": 0.0}, FAST),   # brr
             (46, {"blink_L": 0.5, "blink_R": 0.55, "mouth_open": 0.15}), (56, {"blink_L": 0.0, "blink_R": 0.0, "mouth_open": 0.0, "brow_up": 0.1}, EASE),
             (92, {"brow_up": 0.5, "smile": 0.4}, EASE), (104, {"smile": 0.6, "brow_up": 0.3}), (120, {"smile": 0.25, "brow_up": 0.1}, EASE)])
    blink(c, 72, 4)
    b91 = c.basket(91)
    c.events += [(24, "lower", {}), (64, "lift", {}), (91, "release", {"at": _gl((b91[0], b91[1], b91[2] - 0.010))}), (99, "contact", {})]
    c.extras["noBlink"] = [[30 / FPS, 58 / FPS]]
    tip_at = Vector(c.basket(91)[:3])
    tip_at.z = 0.0
    c.extras["station"] = dict(bowl=_ice_bowl(), bowlHeading=ICE_HEAD, tipAt=tuple(round(v, 4) for v in tip_at), basketSlot=SPIDER_SLOT)
    c.extras["focus"] = F(-0.03, 0.09, 0.04)
    c.extras["scene"] = [dict(kind="bowl", at=_ice_bowl(), r=ICE_R, h=ICE_RIM, water=ICE_WATER),
                         dict(kind="tomato", at=tuple(tip_at), states=[[0, "blanched"]], path=[[0, 91 / FPS, "tool", SPIDER_SLOT], [91 / FPS, 97 / FPS, "fly", (b91[0], b91[1], b91[2] - 0.010), tuple(tip_at), 0.02]])]
    c.extras["zoom"] = 1.0
    c.extras["focus"] = F(0.05, 0.10, 0.05)
    return c


# =================================================================================
# peel: the blanched tomato sits on the counter PEEL_FWD ahead. Squat over it. The right hand
# pinches the skin at the scored X and peels a strip down and round (event 'peel'); the strip
# sticks to the fingers -- a shake -- and drops on the pile at the right front. The left hand
# steadies the tomato and gives it a quarter turn between strips. Four strips, each a bit more
# confident; a look; then the right hand scoops the pile and flicks it back over the right
# shoulder into the compost (event 'flick'), dusts its hands.
# =================================================================================
PEEL_FWD = 0.056
PILE = F(-0.034, PEEL_FWD - 0.040, 0.0)     # skins pile (right front, on the counter)
FLICK_TO = F(-0.120, -0.110, 0.06)          # where the flick sends it (compost, behind right)


def clip_peel():
    N = 222
    c = Clip("peel", N, loop=False)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    T = Vector(F(0, PEEL_FWD, TOM_CZ))              # tomato centre
    top = T + Vector((0, 0, TOM_H - TOM_CZ))
    sp = lambda az, el, out=0.004: T + Vector(F(math.sin(math.radians(az)) * math.cos(math.radians(el)) * (TOM_R + out),
                                                -math.cos(math.radians(az)) * math.cos(math.radians(el)) * (TOM_R + out),
                                                math.sin(math.radians(el)) * (TOM_R * 0.9 + out)))
    WR = lambda p: W_of("R", tuple(p))
    WL = lambda p: W_of("L", tuple(p))
    pinch = top + Vector(F(-0.004, -0.008, -0.002))  # wrist just behind the X: the fingertips pinch the skin
    rest_r = Vector(F(-0.030, PEEL_FWD - 0.030, 0.050))
    pile = Vector(PILE) + Vector((0, 0, 0.012))
    # one strip: reach, pinch (a beat), peel down round the right-front side, stuck, shake, drop
    def strip(f0, sp_, conf):
        d = 1.0 / conf
        k = [
            (f0, {"arm.R": WR(pinch + Vector((0, 0, 0.010))), "hand.R": ME((-40, 30, -60)), "curl.R": (10, 15, 30, 40)}, EASE),
            (f0 + 6 * d, {"arm.R": WR(pinch), "hand.R": ME((-60, 30, -60)), "curl.R": (40, 30, 40, 50)}, EASE),
            (f0 + 9 * d, {"curl.R": (70, 45, 50, 60)}, FAST),                                 # pinch
            (f0 + 13 * d, {"arm.R": WR(sp(-30, 55, 0.0)), "hand.R": ME((-50, 40, -40))}, EASE),
            (f0 + 19 * d, {"arm.R": WR(sp(-48, 22, 0.009)), "hand.R": ME((-20, 50, -30))}, FAST),  # the strip comes away
            (f0 + 22 * d, {"arm.R": WR(sp(-58, 8, 0.016))}),
            (f0 + 25 * d, {"arm.R": WR(sp(-62, 20, 0.022) + Vector((0, 0, 0.018))), "hand.R": ME((-40, 40, -40))}, EASE),   # holds the curl of skin up: a look
            (f0 + 28 * d, {"arm.R": WR(pile + Vector((0, 0, 0.030)))}, EASE),
            (f0 + 30 * d, {"arm.R": WR(pile + Vector((-0.005, 0, 0.022))), "hand.R": ME((-20, 60, -10))}, FAST),   # sticky: shake
            (f0 + 32 * d, {"arm.R": WR(pile + Vector((0.005, 0, 0.028)))}, FAST),
            (f0 + 34 * d, {"arm.R": WR(pile + Vector((-0.002, 0, 0.020))), "curl.R": (10, 15, 30, 40)}, FAST),        # drops it
        ]
        return k, f0 + 13 * d
    keys, peels = [], []
    f = 14
    for i, conf in enumerate((1.0, 1.1, 1.25, 1.45)):
        k, fp = strip(f, i, conf)
        keys += k
        peels.append(fp)
        f += 36 / conf
    f_end = f
    keys = [(0, {"arm.R": WR(rest_r), "hand.R": ME((-20, 40, -50)), "curl.R": (20, 25, 30, 40)}, EASE)] + keys
    keys += [
        (f_end + 4, {"arm.R": WR(rest_r), "hand.R": ME((-20, 40, -50))}, EASE),
        (166, {"arm.R": WR(rest_r)}, EASE),
        (174, {"arm.R": WR(pile + Vector((0, 0, 0.010))), "hand.R": ME((-30, 70, -20)), "curl.R": (10, 10, 15, 20)}, EASE),  # scoop the pile
        (178, {"arm.R": WR(pile + Vector((-0.004, 0.004, 0.006))), "curl.R": (55, 60, 65, 70)}, FAST),
        (184, {"arm.R": WR(Vector(F(-0.036, 0.018, 0.058))), "hand.R": ME((0, 70, -30))}, EASE),        # wind up low
        (188, {"arm.R": WR(Vector(F(-0.034, 0.010, 0.070))), "hand.R": ME((20, 60, -30))}, FAST),
        (190, {"arm.R": WR(Vector(F(-0.030, -0.004, 0.098))), "hand.R": ME((60, 40, -20)), "curl.R": (55, 60, 65, 70)}, FAST),   # flick back over the shoulder
        (192, {"arm.R": WR(Vector(F(-0.032, 0.000, 0.098))), "curl.R": (0, 0, 5, 10)}, FAST),        # release
        (195, {"arm.R": WR(Vector(F(-0.030, -0.004, 0.104)))}, EASE),                                   # overshoot, held
        (203, {"arm.R": WR(Vector(F(-0.032, -0.002, 0.100)))}, EASE),
        (208, {"arm.R": WR(Vector(F(-0.034, 0.004, 0.082))), "hand.R": ME((20, 50, -30))}, EASE),
        (212, {"arm.R": WR(Vector(F(-0.022, 0.026, 0.060))), "hand.R": ME((-30, 50, -60)), "curl.R": (20, 25, 30, 40)}, EASE),  # dusts hands
        (215, {"arm.R": WR(Vector(F(-0.016, 0.028, 0.064)))}, FAST),
        (218, {"arm.R": WR(Vector(F(-0.022, 0.026, 0.060)))}, FAST),
        (222, {"arm.R": WR(rest_r), "hand.R": ME((-20, 40, -50)), "curl.R": (20, 25, 30, 40)}, EASE),
    ]
    c.poses(keys)
    # left hand: steadies on the near-left shoulder; between strips slides round (quarter turn)
    cup = sp(40, 25, 0.010)
    turn = sp(5, 45, 0.010)
    lk = [(0, {"arm.L": WL(cup + Vector(F(0.010, -0.010, 0.016))), "hand.L": (-30, -40, -30), "curl.L": (20, 25, 30, 35)}, EASE),
          (12, {"arm.L": WL(cup), "curl.L": (45, 50, 55, 60)}, EASE)]
    f = 14
    for i, conf in enumerate((1.0, 1.1, 1.25, 1.45)):
        d = 1.0 / conf
        lk += [(f + 19 * d, {"arm.L": WL(cup + Vector((0, 0, -0.0012)))}, FAST),          # braces as the strip tears
               (f + 26 * d, {"arm.L": WL(cup)}, EASE)]
        if i < 3:
            lk += [(f + 30 * d, {"arm.L": WL(turn), "hand.L": (-40, -30, -10)}, EASE),
                   (f + 35 * d, {"arm.L": WL(cup), "hand.L": (-30, -40, -30)}, EASE)]
        f += 36 / conf
    lk += [(166, {"arm.L": WL(cup)}, EASE), (176, {"arm.L": WL(cup + Vector(F(0.012, -0.012, 0.020))), "curl.L": (20, 25, 30, 35)}, EASE),
           (190, {"arm.L": WL(Vector(F(0.034, 0.012, 0.050))), "hand.L": (0, 40, -20)}, FAST),        # counterbalances the flick
           (204, {"arm.L": WL(Vector(F(0.020, 0.028, 0.062))), "hand.L": (-30, -40, -30)}, EASE), (209, {"arm.L": WL(Vector(F(0.014, 0.030, 0.066)))}, FAST),
           (212, {"arm.L": WL(Vector(F(0.020, 0.028, 0.062)))}, FAST),
           (222, {"arm.L": WL(cup + Vector(F(0.010, -0.010, 0.016))), "hand.L": (-30, -40, -30), "curl.L": (20, 25, 30, 35)}, EASE)]
    c.poses(lk)
    c.poses([(0, {"elbow.L": (1.0, 0.2, -0.6), "elbow.R": (-1.0, 0.4, -0.5)}), (186, {"elbow.R": (-1.0, 0.4, -0.5)}), (190, {"elbow.R": (-0.6, -0.6, -0.4)}, FAST), (204, {"elbow.R": (-1.0, 0.4, -0.5)}, EASE)])
    hunch = {"hips.loc": (0.001, -0.006, CROUCH - 0.025), "hips": (16, 2, 0), "spine_01": (6, 1, 0), "spine_02": (4, 1, -2), "chest": (2, 2, -3), "neck": (-18, 2, 12), "head": (-22, 10, 14)}
    bk = []
    f = 14
    for i, conf in enumerate((1.0, 1.1, 1.25, 1.45)):
        d = 1.0 / conf
        bk += [(f + 8 * d, dict(hunch, **{"hips.loc": (0.001, -0.009, CROUCH - 0.027), "hips": (21, 2, 0), "head": (-14, 8, 4), "neck": (-14, 2, 6)}), EASE),   # leans in to find the X
               (f + 19 * d, dict(hunch, **{"hips.loc": (-0.001, -0.004, CROUCH - 0.023), "hips": (12, 0, -6), "chest": (-4, 1, -10), "head": (-26, 12, 18)}), FAST),   # pulls back with the strip
               (f + 25 * d, dict(hunch, **{"hips.loc": (-0.002, -0.006, CROUCH - 0.024), "hips": (15, 0, -8), "chest": (-3, 1, -8), "head": (-16, 2, -6), "neck": (-14, 0, -4)}), EASE),   # looks at it
               (f + 32 * d, dict(hunch, **{"head": (-24, 6, 10)}), EASE)]
        f += 36 / conf
    c.poses([(0, dict(hunch, **{"hips": (12, 1, 0), "head": (-24, 8, 12)}), EASE)] + bk + [
        (156, dict(hunch, **{"head": (-16, 16, 8), "neck": (-14, 4, 6)}), EASE),           # inspects: a tilt
        (166, dict(hunch, **{"head": (-18, -2, 16), "neck": (-16, 0, 10)}), EASE),
        (172, dict(hunch, **{"hips.loc": (-0.004, -0.010, CROUCH - 0.026), "hips": (22, -4, -8), "chest": (4, -3, -12)}), EASE),
        (178, dict(hunch, **{"hips.loc": (-0.004, -0.010, CROUCH - 0.027), "hips": (23, -4, -8), "chest": (4, -3, -12)}), EASE),
        (186, {"hips.loc": (-0.002, 0.000, CROUCH - 0.018), "hips": (10, -2, -14), "spine_01": (4, -1, -6), "spine_02": (2, -1, -6), "chest": (-2, -2, -10), "neck": (-14, 0, -4), "head": (-18, 2, -6)}, EASE),
        (190, {"hips.loc": (0.002, -0.002, CROUCH - 0.016), "hips": (8, 2, 10), "spine_01": (2, 1, 6), "spine_02": (0, 1, 8), "chest": (-6, 2, 12), "neck": (-18, 2, 16), "head": (-22, 10, 20)}, FAST),   # flick: no look
        (196, {"hips.loc": (0.002, -0.001, CROUCH - 0.016), "hips": (7, 2, 12), "spine_02": (0, 1, 9), "chest": (-7, 2, 14), "neck": (-18, 2, 18), "head": (-22, 10, 22)}, EASE),   # holds the follow-through
        (204, {"hips.loc": (0.001, 0.000, CROUCH - 0.018), "hips": (8, 1, 4), "chest": (-3, 1, 4), "head": (-20, 10, 14)}, EASE),
        (212, dict(hunch, **{"hips": (12, 1, 0), "head": (-20, 6, 6)}), EASE),
        (222, dict(hunch, **{"hips": (12, 1, 0), "head": (-24, 8, 12)}), EASE),
    ])
    c.lags.update({"head": 1.6, "neck": 1.0, "chest": 0.8})
    st = {"foot.L": (0.006, 0.006, 0, 22, 0, 0), "foot.R": MF((0.006, 0.008, 0, 24, 0, 0))}     # toes out: the tomato sits between
    c.poses([(0, st), (222, st)])
    c.poses([(0, {"tail": (-4, 8, 10, 14, 10, 24)}), (40, {"tail": (2, -4, 12, -8, 12, -16)}), (80, {"tail": (-4, 8, 10, 14, 10, 24)}), (120, {"tail": (2, -4, 12, -8, 12, -16)}),
             (186, {"tail": (-6, 10, 8, 20, 10, 30)}), (190, {"tail": (14, -12, 22, -20, 20, -40)}, FAST), (222, {"tail": (-4, 8, 10, 14, 10, 24)})])
    c.tail_lag = 2.2
    c.poses([(0, {"ear_01.L": (4, 0, -2), "ear_01.R": (4, 0, 2)}), (40, {"ear_01.L": (10, 0, -4), "ear_01.R": (8, 0, 4)}), (156, {"ear_01.L": (-4, 0, 2), "ear_01.R": (10, 0, 4)}), (190, {"ear_01.L": (-14, 0, 6), "ear_01.R": (-16, 0, -6)}, FAST), (222, {"ear_01.L": (4, 0, -2), "ear_01.R": (4, 0, 2)}, EASE)])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 3})
    fk = [(0, {"brow_down": 0.2, "brow_up": 0.0, "smile": 0.15, "mouth_open": 0.0, "cheek_puff": 0.0, "blink_L": 0.0, "blink_R": 0.0})]
    for i, fp in enumerate(peels):
        fk += [(fp - 6, {"brow_down": 0.5 - i * 0.1, "smile": 0.0 + i * 0.1}), (fp + 6, {"mouth_open": 0.25, "brow_up": 0.3}, FAST), (fp + 14, {"mouth_open": 0.0, "brow_up": 0.0, "smile": 0.2 + i * 0.1}, EASE)]
    fk += [(158, {"brow_up": 0.4, "smile": 0.5, "brow_down": 0.0}, EASE), (186, {"smile": 0.3, "cheek_puff": 0.3}), (190, {"smile": 0.9, "cheek_puff": 0.0, "blink_L": 0.8, "blink_R": 0.2}, FAST), (200, {"blink_L": 0.0, "blink_R": 0.0, "smile": 0.7}, EASE), (222, {"smile": 0.15, "brow_down": 0.2, "brow_up": 0.0}, EASE)]
    face(c, fk)
    blink(c, 60, 4)
    blink(c, 150, 4)
    for fp in peels:
        c.events.append((round(fp), "peel", {}))
    c.events += [(178, "grab", {"hand": "R"}), (192, "flick", {"at": _gl(F(-0.032, 0.000, 0.098))})]
    c.extras["noBlink"] = [[186 / FPS, 202 / FPS]]
    pe = [round(fp) / FPS for fp in peels]
    c.extras["station"] = dict(tomato=F(0, PEEL_FWD, 0), pile=PILE, flickTo=FLICK_TO)
    c.extras["focus"] = F(0.0, 0.04, 0.06)
    c.extras["scene"] = [dict(kind="tomato", at=F(0, PEEL_FWD, 0), states=[[0, "blanched"], [pe[0], "peeling"], [pe[3] + 0.3, "peeled"]]),
                         dict(kind="skins", at=PILE, states=[[0, "gone"], [pe[0] + 0.5, "pile"]], path=[[178 / FPS, 192 / FPS, "at", F(-0.034, 0.0, 0.07)], [192 / FPS, 210 / FPS, "fly", F(-0.032, 0.000, 0.098), FLICK_TO, 0.05], [210 / FPS, 99, "at", FLICK_TO]])]
    c.extras["scene_check"] = [(F(0, PEEL_FWD, TOM_CZ), TOM_R - 0.004)]
    c.extras["zoom"] = 1.6
    return c


# =================================================================================
# wedge: chef's knife (props dyn_knife) in the right hand, the peeled tomato on the board
# WEDGE_FWD ahead (board top BOARD_T). Per cut: an outboard raise up past the right cheek
# (tip high, clear of the head), cock, a 3-frame strike that stops dead on the board (broken
# tangent) -- the soft tomato gives -- then the rocking finish (heel up, heel down, twice),
# lift. The left hand claws the tomato top while the blade rocks, lifts clear for the strike,
# and turns the tomato 60 deg between cuts (3 radial cuts -> 6 wedges). Finally the blade
# turns flat and slides the wedges aside (event 'slide'). One-shot per tomato.
# =================================================================================
WEDGE_FWD = 0.072
WEDGE_X = -0.008
WEDGE_HEAD = 12        # blade heading for every cut (the tomato turns, not the knife)


def knife_frame(edge_pt, u, pitch, head, roll=0.0):
    """tool value placing the point `u` along the blade's edge at edge_pt (root space).
    pitch: deg tip-down (+) / tip-up (-); head: + = tip toward the left; roll: + = spine
    rolls toward the left (90 = blade flat, edge pointing right)."""
    d = spider_dir(pitch, head)
    up = Vector((0, 0, 1))
    up = (up - d * up.dot(d)).normalized()
    up = Quaternion(d, math.radians(-roll)) @ up
    g = Vector(edge_pt) - d * u + up * KNIFE_DROP
    return tool_at(tuple(g), tuple(d), tuple(up))


def clip_wedge():
    N = 168
    c = Clip("wedge", N, loop=False)
    c.arm_mode = {"L": "ik", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=0)}
    c.tool_side, c.tool_name = "R", "knife"
    T = Vector(F(WEDGE_X, WEDGE_FWD, BOARD_T + TOM_CZ))
    top_z = BOARD_T + TOM_H
    hd = math.radians(WEDGE_HEAD)
    centre_on_board = Vector(F(WEDGE_X, WEDGE_FWD, BOARD_T))
    U = 0.050                                     # the tomato centre sits this far along the blade
    raise_g = lambda k=0.0, h=0.0, t=0.0: tool_at(tuple(Vector(F(-0.046 - k * 0.002, 0.012 - h * 0.3, 0.108 + k * 0.003 + h))), tuple(Vector(F(-0.26 - t, 0.12 + t, 0.96)).normalized()), (0.3, 0.9, 0.2))
    RAISE = [(0.0, 0.0), (-0.010, -0.10), (0.004, -0.06)]   # per cut: height, blade tilt (the 2nd is a quick short chop)
    above = lambda dz, pitch=0.0: knife_frame(centre_on_board + Vector((0, 0, dz)), U, pitch, WEDGE_HEAD)
    rest = lambda: knife_frame(centre_on_board + Vector(F(-0.012, -0.006, 0.020)), U, 10, WEDGE_HEAD + 6)
    tool = [(0, {"tool": rest()}, EASE)]
    contacts = []
    f = 6
    for i in range(3):
        tool += [
            (f + 8 + (2 if i == 1 else 0), {"tool": raise_g(0, *RAISE[i])}),          # outboard raise, tip high
            (f + 12 + (i == 2) * 2, {"tool": raise_g(1, *RAISE[i])}, EASE),           # cock (a held beat before the last)
            (f + 15, {"tool": above(0.020, 2)}, FAST),
            (f + 17, {"tool": above(0.0005, 0)}, HIT),               # stops dead on the board
            (f + 20, {"tool": above(-0.0005, 0)}, EASE),
            (f + 24, {"tool": knife_frame(centre_on_board + Vector(F(0, 0.004, 0.0)), U, -16, WEDGE_HEAD)}),   # rock: heel up, tip down
            (f + 28, {"tool": above(0.0, 0)}),
            (f + 31, {"tool": knife_frame(centre_on_board + Vector(F(0, 0.004, 0.0)), U, -12, WEDGE_HEAD)}),
            (f + 34, {"tool": above(0.0, 0)}, EASE),
        ]
        contacts.append(f + 17)
        c.events.append((f + 17, f"cut{i + 1}", {}))
        f += 40
    # f = 126: the blade turns flat and slides the wedges aside to the left
    flat = lambda dx, dz: knife_frame(centre_on_board + Vector(F(dx + 0.012, -0.030, dz)), 0.036, 0, 90, 90)
    tool += [
        (f + 0, {"tool": rest()}, EASE),
        (f + 8, {"tool": flat(-0.004, 0.003)}, EASE),
        (f + 12, {"tool": flat(0.000, 0.001)}, HIT),
        (f + 20, {"tool": flat(0.030, 0.001)}, EASE),                # push
        (f + 26, {"tool": flat(0.034, 0.010)}, EASE),
        (f + 36, {"tool": rest()}, EASE),
        (N, {"tool": rest()}, EASE),
    ]
    c.poses(tool)
    # left hand: claw on top while the blade rocks; lifts clear for every strike; turns the tomato
    claw = T + Vector(F(0.024, -0.020, TOM_H - TOM_CZ - 0.010))
    clear = Vector(F(0.030, 0.026, 0.058))      # relaxed, near the tomato, out of the blade's way
    turn_a, turn_b = T + Vector(F(0.020, 0.004, 0.016)), T + Vector(F(0.008, -0.020, 0.020))
    WL = lambda p: W_of("L", tuple(p))
    lk = [(0, {"arm.L": WL(clear), "hand.L": (-20, -30, -30), "curl.L": (20, 25, 30, 35)}, EASE)]
    f = 6
    for i in range(3):
        lk += [(f + 8, {"arm.L": WL(clear)}, EASE),
               (f + 19, {"arm.L": WL(clear)}),
               (f + 22, {"arm.L": WL(claw), "curl.L": (55, 60, 65, 70), "hand.L": (-60, -30, -20)}, EASE),
               (f + 24, {"arm.L": WL(claw + Vector((0, 0, -0.0015)))}, FAST),
               (f + 31, {"arm.L": WL(claw + Vector((0, 0, -0.0015)))}),
               (f + 34, {"arm.L": WL(claw)}, EASE)]
        if i < 2:
            lk += [(f + 36, {"arm.L": WL(turn_a), "curl.L": (40, 45, 50, 55)}, EASE), (f + 40, {"arm.L": WL(turn_b)}, EASE)]
        f += 40
    lk += [(126, {"arm.L": WL(clear), "curl.L": (20, 25, 30, 35)}, EASE), (138, {"arm.L": WL(clear + Vector(F(0.004, 0.0, 0.006)))}, EASE),
           (150, {"arm.L": WL(clear + Vector(F(-0.006, 0.0, -0.006))), "hand.L": (-10, 30, -30)}, EASE), (N, {"arm.L": WL(clear), "hand.L": (-20, -30, -30)}, EASE)]
    c.poses(lk)
    c.poses([(0, {"elbow.L": (1.0, 0.2, -0.6), "elbow.R": (-1.0, 0.0, -0.4), "curl.R": (72, 78, 82, 86)})])
    # body: weight shifts onto the right for the raise, drops into the strike (the trunk keeps
    # going a beat after the knife stops), settles over the rocking
    base = {"hips.loc": (0.001, -0.004, CROUCH - 0.016), "hips": (14, 1, 0), "spine_01": (5, 1, 0), "spine_02": (3, 1, -2), "chest": (1, 2, -4), "neck": (-18, 2, 12), "head": (-22, 10, 14)}
    up = {"hips.loc": (-0.004, 0.002, CROUCH - 0.008), "hips": (6, -3, -8), "spine_01": (0, -2, -5), "spine_02": (-2, -2, -6), "chest": (-6, -3, -8), "neck": (-16, 2, 18), "head": (-18, 14, 22)}
    down = {"hips.loc": (0.002, -0.007, CROUCH - 0.021), "hips": (18, 2, 4), "spine_01": (7, 1, 2), "spine_02": (5, 1, 1), "chest": (4, 2, 0), "neck": (-20, 2, 12), "head": (-24, 10, 14)}
    bk = [(0, base, EASE)]
    f = 6
    for i in range(3):
        bk += [(f + 10, up, EASE), (f + 13, dict(up, **{"hips.loc": (-0.005, 0.003, CROUCH - 0.007)}), EASE),
               (f + 17, dict(down, **{"hips.loc": (0.002, -0.006, CROUCH - 0.018)}), FAST),
               (f + 20, down, EASE),                           # follow-through after the blade stopped
               (f + 26, dict(base, **{"hips.loc": (0.001, -0.006, CROUCH - 0.019)}), EASE),
               (f + 34, base, EASE)]
        f += 40
    bk += [(134, dict(base, **{"hips.loc": (-0.004, -0.009, CROUCH - 0.022), "hips": (20, -3, -6), "chest": (3, -2, -8)}), EASE),
           (146, dict(base, **{"hips.loc": (0.004, -0.007, CROUCH - 0.018), "hips": (14, 3, 10), "chest": (0, 3, 8), "head": (-24, 6, 4)}), EASE),
           (158, dict(base, **{"head": (-14, 14, 10), "neck": (-14, 2, 8)}), EASE),     # admires the wedges
           (N, base, EASE)]
    c.poses(bk)
    c.lags.update({"head": 1.5, "neck": 1.0, "chest": 0.7, "spine_02": 0.4})
    st = {"foot.L": (0.004, 0.004, 0, 10, 0, 0), "foot.R": MF((0.004, 0.012, 0, 16, 0, 0))}
    c.poses([(0, st), (N, st)])
    tl = [(0, {"tail": (-4, 6, 10, 12, 10, 24)})]
    f = 6
    for i in range(3):
        tl += [(f + 12, {"tail": (-10, -8, 6, -14, 6, -24)}), (f + 18, {"tail": (18, 8, 26, 14, 26, 30)}, FAST), (f + 30, {"tail": (-4, 6, 10, 12, 10, 24)})]
        f += 40
    tl += [(146, {"tail": (-4, 14, 10, 24, 10, 40)}), (N, {"tail": (-4, 6, 10, 12, 10, 24)})]
    c.poses(tl)
    c.tail_lag = 1.6
    ek = [(0, {"ear_01.L": (2, 0, 0), "ear_01.R": (2, 0, 0), "ear_02.L": (0, 0, 0), "ear_02.R": (0, 0, 0)})]
    f = 6
    for i in range(3):
        ek += [(f + 13, {"ear_01.L": (-10, 0, 4), "ear_01.R": (-12, 0, -4)}), (f + 18, {"ear_01.L": (24, 0, -4), "ear_01.R": (20, 0, 4), "ear_02.L": (20, 0, 0), "ear_02.R": (18, 0, 0)}, FAST),
               (f + 26, {"ear_01.L": (2, 0, 0), "ear_01.R": (2, 0, 0), "ear_02.L": (-4, 0, 0), "ear_02.R": (-4, 0, 0)}, EASE)]
        f += 40
    c.poses(ek + [(N, {"ear_01.L": (2, 0, 0), "ear_01.R": (2, 0, 0), "ear_02.L": (0, 0, 0), "ear_02.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 1, "ear_01.R": 1.8, "ear_02.L": 2, "ear_02.R": 2.8})
    fk = [(0, {"brow_down": 0.3, "brow_angry": 0.0, "smile": 0.1, "mouth_open": 0.0, "cheek_puff": 0.0, "blink_L": 0.0, "blink_R": 0.0, "brow_up": 0.0})]
    f = 6
    for i in range(3):
        fk += [(f + 12, {"brow_angry": 0.55, "cheek_puff": 0.5, "brow_down": 0.1}), (f + 17, {"cheek_puff": 0.0, "mouth_open": 0.3, "blink_L": 0.35, "blink_R": 0.35}, FAST),
               (f + 26, {"mouth_open": 0.0, "brow_angry": 0.15, "blink_L": 0.0, "blink_R": 0.0, "brow_down": 0.35}, EASE)]
        f += 40
    fk += [(138, {"smile": 0.3, "brow_angry": 0.0, "brow_down": 0.1}), (158, {"smile": 0.75, "brow_up": 0.5, "brow_down": 0.0}, EASE), (N, {"smile": 0.2, "brow_up": 0.0, "brow_down": 0.3}, EASE)]
    face(c, fk)
    blink(c, 112, 4)
    for fc in contacts:
        c.events.append((fc, "contact", {"bone": "prop.R"}))
    c.events += [(140, "slide", {})]
    c.extras["noBlink"] = [[0, 104 / FPS]]
    c.extras["station"] = dict(tomato=F(WEDGE_X, WEDGE_FWD, BOARD_T), board=BOARD_T, slideTo=F(WEDGE_X + 0.038, WEDGE_FWD - 0.004, BOARD_T))
    c.extras["focus"] = F(-0.01, 0.05, 0.08)
    ce = [fc / FPS for fc in contacts]
    c.extras["scene"] = [dict(kind="board", at=F(0, WEDGE_FWD + 0.095, 0)),
                         dict(kind="tomato", at=F(WEDGE_X, WEDGE_FWD, BOARD_T), states=[[0, "peeled"], [ce[2], "wedges"]],
                              path=[[132 / FPS, 146 / FPS, "fly", F(WEDGE_X, WEDGE_FWD, BOARD_T), F(WEDGE_X + 0.038, WEDGE_FWD - 0.004, BOARD_T), 0.0], [146 / FPS, 99, "at", F(WEDGE_X + 0.038, WEDGE_FWD - 0.004, BOARD_T)]])]
    c.extras["scene_check"] = [(tuple(T), TOM_R - 0.004)]
    c.extras["zoom"] = 1.5
    return c


# =================================================================================
# put_board: put_down onto the raised cutting board (the core put_down reaches the counter:
# its hands would sink BOARD_T into the board). Shallower stoop, a careful two-handed set-down,
# a little pat to make sure the round tomato doesn't roll. Event 'release' as core put_down.
# =================================================================================
def clip_put_board():
    from anim_clips_core import manip_base, two_hand, STAND, FEET, LOW, HOLD
    N = 40
    c = Clip("put_board", N, loop=False)
    manip_base(c)
    hi = add(LOW, (0, 0, BOARD_T))
    HOLD = HOLD_TOM                         # the core HOLD puts a 56 mm tomato inside the chest
    bow = {"hips.loc": (0.0, 0.008, CROUCH - 0.010), "hips": (22, 0, 0), "spine_01": (9, 0, 0), "spine_02": (6, 0, 0), "chest": (5, 0, 0), "neck": (-16, 0, 0), "head": (-18, 0, 0)}
    c.poses([(0, STAND, EASE), (12, bow, EASE), (16, dict(bow, **{"hips.loc": (0, 0.008, CROUCH - 0.012)}), EASE), (22, dict(bow, **{"head": (-12, 4, 6)}), EASE),
             (32, dict(STAND, **{"chest": (-3, 0, 0), "head": (2, 0, 0)}), EASE), (40, STAND, EASE)])
    two_hand(c, [(0, HOLD, 0.016, EASE), (12, add(hi, (0, 0, 0.010)), 0.016, EASE), (16, hi, 0.016, EASE), (18, hi, 0.026, FAST),
                 (21, add(hi, (0, 0, 0.026)), 0.030, EASE), (24, add(hi, (0, 0, 0.024)), 0.022, FAST), (27, add(hi, (0, 0, 0.030)), 0.030, EASE),   # pat
                 (40, add(HOLD, (0, 0.014, -0.022)), 0.028, EASE)])
    c.poses([(0, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}), (16, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}), (18, {"curl.L": (10, 10, 15, 20), "curl.R": (10, 10, 15, 20)}, FAST), (40, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)})])
    c.poses([(0, FEET)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (16, {"tail": (12, -4, 18, -6, 12, -10)}), (40, {"tail": (-6, 6, 10, 10, 10, 20)})])
    face(c, [(0, {"smile": 0.2, "brow_up": 0.0}), (16, {"smile": 0.1, "brow_down": 0.3}), (26, {"smile": 0.6, "brow_up": 0.4, "brow_down": 0.0}, EASE), (40, {"smile": 0.3, "brow_up": 0.1}, EASE)])
    c.events.append((17, "release", {"hands": "LR"}))
    c.extras.update(grip="hands", low=hi, hold=HOLD, surface=BOARD_T)
    c.extras["scene"] = [dict(kind="board", at=F(0, 0.05 + 0.10, 0)), dict(kind="tomato", at=F(0, 0.05, BOARD_T), states=[[0, "peeled"]], path=[[0, 17 / FPS, "mid"]])]
    c.extras["zoom"] = 1.6
    return c


# =================================================================================
# carry_spider: walking with the spider held out in the right hand (the carry pose that
# scoop / dip / dip_ice start and end on), basket kept level so the tomato rides safely:
# the hand counters the body bob (lags it, a little drop after each contact), the left arm
# swings for balance, careful shorter steps, eyes on the basket now and then.
# =================================================================================
def clip_carry_spider():
    N = 22
    c = Clip("carry_spider", N)
    spider_grips(c)
    c.arm_mode["L"] = "ik"
    S = 0.075
    v = S / N
    half = v * 13 / 2
    footsteps(c, N, lambda f: v, {"L": [(13, 22, -half, 0.010, 2.0)], "R": [(2, 11, -half, 0.010, 2.0)]}, {"L": -half, "R": -half + 11 * v}, True, yaw=7, width=0.001, heel=-12, toeoff=30)
    c.extras["rootSpeed"] = v * FPS
    d = CROUCH - 0.004
    h = N / 2
    c.poses([
        (0, {"hips.loc": (0.0008, 0, d - 0.0012), "hips": (8, 0, -7)}),
        (h * 0.25, {"hips.loc": (0.0026, 0, d - 0.0050)}, EASE),
        (h * 0.5, {"hips.loc": (0.0050, 0, d + 0.0004), "hips": (8, -5, 0)}),
        (h * 0.75, {"hips.loc": (0.0028, 0, d + 0.0020)}, EASE),
        (h, {"hips.loc": (-0.0008, 0, d - 0.0012), "hips": (8, 0, 7)}),
        (h * 1.25, {"hips.loc": (-0.0026, 0, d - 0.0050)}, EASE),
        (h * 1.5, {"hips.loc": (-0.0050, 0, d + 0.0004), "hips": (8, 5, 0)}),
        (h * 1.75, {"hips.loc": (-0.0028, 0, d + 0.0020)}, EASE),
    ])
    c.poses([
        (0, {"spine_01": (0, 1, 3), "spine_02": (0, 1, 3), "chest": (-3, 2, 2), "neck": (-14, 2, 6), "head": (-18, 6, 8)}),
        (h * 0.5, {"spine_01": (0, -1, 0), "spine_02": (0, -1, 0), "chest": (-4, -2, -2), "neck": (-15, 2, 6), "head": (-20, 6, 10)}),
        (h, {"spine_01": (0, -1, -3), "spine_02": (0, -1, -3), "chest": (-3, -2, -4), "neck": (-13, 2, 2), "head": (-16, 4, 0)}),     # glance at the basket
        (h * 1.5, {"spine_01": (0, 1, 0), "spine_02": (0, 1, 0), "chest": (-4, 2, 0), "neck": (-15, 2, 6), "head": (-19, 6, 8)}),
    ])
    c.lags.update({"head": 1.5, "neck": 1.0, "chest": 0.5})
    G = lambda x, f, z, pitch, head=0.0, roll=0.0: (tuple(Vector(F(x + GRIP_DX, f, z)) + spider_dir(pitch, head + SPIDER_YAW) * SPIDER_BASKET), pitch, head + SPIDER_YAW, roll)
    keys = []
    for k, (dz, dx, dp) in enumerate([(0.0, 0.0, 0.0), (-0.0018, 0.0006, 0.6), (0.0006, 0.0, -0.3), (0.0, 0.0, 0.0), (-0.0018, -0.0006, 0.6), (0.0006, 0.0, -0.3)]):
        f = [0, 3, 7, 11, 14, 18][k]
        keys.append((f,) + G(-0.006 + dx, 0.034, 0.084 + dz, 3 + dp))
    spider_track(c, keys)
    c.lags.update({"tool": 1.5})
    fwd_, back_ = (0.010, -0.016, 0.010), (0.008, 0.012, 0.004)
    c.poses([(0, {"arm.L": add(ARM_HANG, back_), "hand.L": (-20, 70, 0)}), (h, {"arm.L": add(ARM_HANG, fwd_), "hand.L": (30, 60, 0)})])
    c.lags.update({"arm.L": 2})
    c.poses([(0, {"curl.L": (40, 45, 50, 55), "curl.R": (72, 78, 82, 86), "elbow.L": (0.6, 1.0, -0.3), "elbow.R": (-1.0, 0.5, -0.6)})])
    c.poses([(0, {"tail": (-4, 10, 8, 18, 10, 26)}), (h, {"tail": (-4, -10, 8, -18, 10, -26)})])
    c.tail_lag = 1.8
    c.poses([(0, {"ear_01.L": (4, 0, 0), "ear_01.R": (3, 0, 0)}), (3, {"ear_01.L": (-5, 0, 0), "ear_01.R": (-6, 0, 0)}), (h, {"ear_01.L": (3, 0, 0), "ear_01.R": (4, 0, 0)}), (h + 3, {"ear_01.L": (-6, 0, 0), "ear_01.R": (-5, 0, 0)})])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 2.5})
    face(c, [(0, {"smile": 0.25, "brow_down": 0.15}), (h, {"smile": 0.3, "brow_down": 0.25})])
    c.extras["scene"] = [dict(kind="tomato", at=(0, 0, 0), states=[[0, "scored"]], path=[[0, 99, "tool", SPIDER_SLOT]])]
    c.extras["zoom"] = 1.1
    c.extras["focus"] = F(0.02, 0.09, 0.07)
    return c


CLIPS = [clip_score, clip_dip, clip_scoop, clip_dip_ice, clip_peel, clip_wedge, clip_put_board, clip_carry_spider]


# =================================================================================
# geometry check (run this file directly in Blender; inert when imported by anim_build)
# =================================================================================
def _segdist(c, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (c - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (a + ab * t - c).length


def _check():
    import bpy

    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    a = dict(zip(argv[::2], argv[1::2]))
    names = a.get("--check", "").split(",")
    sys.argv = [sys.argv[0]]  # keep anim_build's arg parser out of it
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.get("--rig", "assets/models/rat.glb")), bone_heuristic="TEMPERANCE")
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    rest = L.Rest(arm)
    fns = {fn.__name__[5:]: fn for fn in CLIPS}
    for nm in names:
        c = fns[nm]()
        tcur = getattr(c, "basket", None) or c.ch.get("tool")
        frames = [int(x) for x in a["--frames"].split(",")] if "--frames" in a else sorted({int(k) for k in getattr(tcur, "f", [])} | {0, c.length // 2})
        print(f"== {nm} ({c.length} fr)")
        for fr in frames:
            p = L.solve_frame(c, rest, fr)
            Dc, P = p.fk()
            out = []
            for s in ("L", "R"):
                mode = c.arm_mode[s]
                if mode == "fk":
                    continue
                ph = p.point(f"prop.{s}", rest.head(f"prop.{s}"))
                if mode == "grip" and p.tool is not None:
                    gr = c.grips[s]
                    tp, tq = p.tool
                    want = tp + tq @ Vector(gr.get("offset", (0, 0, 0)))
                    err = (ph - want).length
                else:
                    av = Vector(c.get(f"arm.{s}", fr, (0, 0, 0)))
                    wt = rest.head(f"hand.{s}") + av
                    if c.arm_space[s] == "chest":
                        wt = p.point("chest", wt)
                    err = (P[f"hand.{s}"] - wt).length
                sh = P[f"upper_arm.{s}"]
                out.append(f"{s}: err={err*1000:4.1f}mm reach={(P[f'hand.{s}'] - sh).length*1000:4.1f}/{REACH*1000:.0f} prop=({ph.x:+.3f},{-ph.y:.3f},{ph.z:.3f})")
            nose = p.point("nose", rest.tail("nose")) if rest.has("nose") else Vector()
            head = P["head"]
            tip = ""
            if p.tool is not None:
                tp, tq = p.tool
                L_tip = {"paring_knife": PARING_TIP, "spider": SPIDER_BASKET, "knife": KNIFE_TIP}.get(c.tool_name, 0.1)
                tt = tp + tq @ Vector((0, -L_tip, 0))
                tip = f" tip=({tt.x:+.3f},{-tt.y:.3f},{tt.z:.3f}) grip=({tp.x:+.3f},{-tp.y:.3f},{tp.z:.3f})"
            hb = rest.head("head")
            cran = p.point("head", hb + Vector((0, -0.002, 0.022)))
            muz = p.point("head", hb + Vector((0, -0.040, 0.012)))
            snout = p.point("head", hb + Vector((0, -0.062, 0.012)))
            segs, clr = [], []
            if p.tool is not None:
                butt = {"paring_knife": 0.032, "spider": 0.060, "knife": 0.048}.get(c.tool_name, 0.03)
                tb = tp + tq @ Vector((0, butt, 0))
                segs.append(("tool", tb, tt))
                # torso capsule (hips -> neck) and belly: the handle butt must stay outside
                for k_ in range(0, 13):
                    q_ = tb + (tt - tb) * (k_ / 12) * min(1.0, 0.09 / max((tt - tb).length, 1e-6))
                    for (a_, b_, rr_) in ((P["spine_01"], P["neck"], 0.027), (P["hips"], P["spine_02"], 0.031)):
                        d_ = _segdist(q_, a_, b_) - rr_
                        if d_ < 0.002:
                            clr.append(f"butt-body={d_*1000:+.0f}mm")
                            break
                    else:
                        continue
                    break
            for s in ("L", "R"):
                if c.arm_mode[s] != "fk":
                    segs.append((s, P[f"forearm.{s}"], P[f"hand.{s}"] + (P[f"hand.{s}"] - P[f"forearm.{s}"]).normalized() * 0.012))
            for nm_, a_, b_ in segs:
                for cn, cc, rr in (("cran", cran, 0.030), ("muz", muz, 0.020), ("snout", snout, 0.013)):
                    d_ = _segdist(cc, a_, b_) - rr
                    if d_ < 0.006:
                        clr.append(f"{nm_}-{cn}={d_*1000:+.0f}mm")
            if getattr(c, "basket", None) is not None and "stepH" in c.extras.get("station", {}):
                # spider: the tool segment must clear the pot rim (cylinder) -- sample the handle
                pc = Vector(_pot_pt(POT_D, 0))
                tp_, tq_ = p.tool
                d_ = tq_ @ Vector((0, -1, 0))
                worst = 9
                for k in range(0, 31):
                    q_ = tp_ + d_ * (SPIDER_BASKET * k / 30)
                    rr_ = math.hypot(q_.x - pc.x, q_.y - pc.y)
                    if abs(rr_ - POT_R) < 0.008:
                        worst = min(worst, q_.z - RIM_Z)
                b_ = Vector(c.basket(fr)[:3])
                rb = math.hypot(b_.x - pc.x, b_.y - pc.y)
                clr.append(f"rimclr={worst*1000:+.0f}mm bk_r={rb*1000:.0f} bk_z={(b_.z-WATER_Z)*1000:+.0f}" if worst < 9 else f"bk_r={rb*1000:.0f} bk_z={(b_.z-WATER_Z)*1000:+.0f}")
            sc = c.extras.get("scene_check") if "stepH" not in c.extras.get("station", {}) else None
            if sc:
                for nm_, a_, b_ in segs:
                    for cc, rr in sc:
                        d_ = _segdist(Vector(cc), a_, b_) - rr
                        if d_ < 0.003:
                            clr.append(f"{nm_}-obj={d_*1000:+.0f}mm")
            if sc:
                for cn, cc, rr in (("cran", cran, 0.030), ("muz", muz, 0.020), ("snout", snout, 0.013)):
                    for oc, orr in sc:
                        d_ = (cc - Vector(oc)).length - rr - orr
                        if d_ < 0.010:
                            clr.append(f"{cn}-obj={d_*1000:+.0f}mm")
            shL, shR = P["upper_arm.L"], P["upper_arm.R"]
            print(f" f{fr:3d} {' | '.join(out)}\n      nose=({nose.x:+.3f},{-nose.y:.3f},{nose.z:.3f}) cran=({cran.x:+.3f},{-cran.y:.3f},{cran.z:.3f}) shL=({-shL.y:.3f},{shL.z:.3f}){tip} {' '.join(clr)}")


# =================================================================================
# fragment generator: content/scene/animation/tomato.json is computed from the clip stations.
#   blender -b --factory-startup -P tools/blender/anim_clips_tomato.py -- --fragment [out.json]
# World fallbacks below mirror the props placement (props.json); places resolve through
# ref -> prop nodes at runtime, so moving a prop moves the station.
# =================================================================================
def _gen_fragment(out):
    import json
    R = lambda v, n=4: [round(x, n) for x in v]
    def local(yaw_deg, x_left, fwd):
        p = math.radians(yaw_deg)
        left = (math.cos(p), -math.sin(p)); f = (math.sin(p), math.cos(p))
        return (x_left * left[0] + fwd * f[0], x_left * left[1] + fwd * f[1])
    CT = 0.92
    places = {}
    # --- score (tomatoes at score_station + base fetch slots (-0.045,0,-0.06),(0,..),(0.045,..)) ---
    SS = (0.65, CT, -0.15)
    places["score_station"] = {"at": list(SS), "note": "tomato drop zone (moved off prop_egg_bowl); scorer works behind it facing the camera"}
    tom = {k: (SS[0] + dx, SS[2] - 0.06) for k, dx in ((1, -0.045), (2, 0.0), (3, 0.045))}
    for k, (x, z) in tom.items():
        places[f"score_{k}"] = {"ref": "score_station", "offset": R([x - SS[0], 0, z - SCORE_FWD - SS[2]]), "yaw": 0, "y": CT}
    places["scorer_wait"] = {"ref": "score_station", "offset": [-0.10, 0, 0.06], "yaw": 20, "y": CT}
    # --- scoop from the right (yaw -90): clip tomato at F(-0.020, 0.205) ---
    for k, (x, z) in tom.items():
        ox, oz = local(-90, -0.020, 0.205)
        places[f"scoop_{k}"] = {"ref": "score_station", "offset": R([x - ox - SS[0], 0, z - oz - SS[2]]), "yaw": -90, "y": CT}
    # --- spider rest, range, blanch step ---
    places["spider_rest"] = {"socket": "socket_rest_spider", "at": [0.78, CT, -0.16]}
    places["range_front"] = {"ref": "burner_pot", "at": [1.40, 0.955, -0.30], "offset": [-0.22, 0, 0.17], "y": 0.955}
    POT = (1.62, -0.47); STEP_TOP = 0.955 + STEP_H
    d = (math.sin(math.radians(70 + POT_HEAD)), math.cos(math.radians(70 + POT_HEAD)))  # rat faces yaw 70 (+x, a little toward camera); pot 12 deg to its right
    rat = (POT[0] - POT_D * d[0], POT[1] - POT_D * d[1])
    yaw_b = math.degrees(math.atan2(d[0], d[1])) - POT_HEAD
    places["blanch_step"] = {"stand": "blancher", "ref": "burner_pot", "at": R([rat[0], STEP_TOP, rat[1]]), "offset": R([rat[0] - POT[0], 0, rat[1] - POT[1]]), "y": round(STEP_TOP, 4), "yaw": round(yaw_b, 2),
                             "note": "needs props stand_blancher (top 0.128 above the grate) + a director surface; until then the rat floats on the fallback"}
    # --- ice bath: rat front-left facing the bowl; the tip lands at clip tipAt ---
    BOWL = (0.8, -0.4)
    dv = (-0.6, -0.8)   # rat -> bowl (the rat stands front-right of the bowl; it tips to its left, toward the front)
    irat = (BOWL[0] - ICE_D * dv[0], BOWL[1] - ICE_D * dv[1]); yaw_i = math.degrees(math.atan2(dv[0], dv[1])) - ICE_HEAD
    places["ice_spot"] = {"ref": "ice_bath", "offset": R([irat[0] - BOWL[0], 0, irat[1] - BOWL[1]]), "yaw": round(yaw_i, 2), "y": CT}
    TIP = clip_dip_ice().extras["station"]["tipAt"]  # blender root space
    tx, tz = local(yaw_i, TIP[0], -TIP[1])
    places["ice_drop"] = {"ref": "ice_bath", "offset": R([irat[0] + tx - BOWL[0], 0, irat[1] + tz - BOWL[1]]), "y": CT}
    # --- peel beside the compost (skins flicked back over the right shoulder land in it) ---
    COMP = (0.06, -0.5); yaw_p = -90
    prat = (-0.06, -0.40)
    fx, fz = local(yaw_p, 0, PEEL_FWD)
    places["peel_spot"] = {"ref": "compost", "offset": R([prat[0] - COMP[0], 0, prat[1] - COMP[1]]), "yaw": yaw_p, "y": CT}
    places["peel_tom"] = {"ref": "compost", "offset": R([prat[0] + fx - COMP[0], 0, prat[1] + fz - COMP[1]]), "y": CT}
    PILE = clip_peel().extras["station"]["pile"]
    px, pz = local(yaw_p, PILE[0], -PILE[1])
    places["skin_pile"] = {"ref": "compost", "offset": R([prat[0] + px - COMP[0], 0, prat[1] + pz - COMP[1]]), "y": CT}
    # --- board: three cut spots along the back edge (cut east -> west; wedges slide +x) ---
    BC = (-0.35, -0.30); BT = 0.962
    WX, WF = WEDGE_X, WEDGE_FWD
    cuts = {3: (-0.30, -0.395), 2: (-0.37, -0.40), 1: (-0.44, -0.405)}
    for k, (x, z) in cuts.items():
        places[f"cut_{k}"] = {"ref": "board", "offset": R([x - BC[0], 0, z - BC[1]]), "y": BT}
        sx, sz = x - WX, z - WF   # yaw 0: left = +x
        places[f"cut_stand_{k}"] = {"ref": "board", "offset": R([sx - BC[0], 0, sz - BC[1]]), "yaw": 0, "y": CT}
        places[f"put_stand_{k}"] = {"ref": "board", "offset": R([x - BC[0], 0, z - 0.055 - BC[1]]), "yaw": 0, "y": CT}
        places[f"slide_{k}"] = {"ref": "board", "offset": R([x + 0.038 - BC[0], 0, z - 0.004 - BC[1]]), "y": BT}
    places["knife_rest_t"] = {"at": [-0.20, CT, -0.50]}
    objects = [
        {"id": "spider", "type": "spider", "state": "_", "at": "spider_rest"},
        {"id": "knife", "type": "knife", "state": "_", "at": "knife_rest_t"},
    ] + [{"id": f"skins_{k}", "type": "skin", "state": "gone", "at": "skin_pile"} for k in (1, 2, 3)]
    SLOT = SPIDER_SLOT
    score = {"id": "score", "after": ["fetch_tomatoes"], "steps": [{"rat": "scorer", "pick": "paring_knife", "hand": "R"}]}
    for k in (1, 2, 3):
        score["steps"] += [{"rat": "scorer", "do": "score", "at": f"score_{k}", "face": f"tomato_{k}", "look": f"tomato_{k}"},
                           {"state": f"tomato_{k}", "to": "scored", "rat": "scorer", "on": "scored"}]
    score["steps"] += [{"rat": "scorer", "put": "paring_knife", "at": "score_station", "slot": [0.05, 0, 0.03]}, {"rat": "scorer", "walk": "scorer_wait"}]
    bl = {"id": "blanch", "after": ["score", "pot_to_burner"], "steps": [{"rat": "blancher", "pick": "spider", "hand": "R"}]}
    order = [(3, "peeler_1"), (2, "peeler_2"), (1, "peeler_1")]
    for n, (k, pe) in enumerate(order):
        bl["steps"] += [
            {"rat": "blancher", "do": "scoop", "at": f"scoop_{k}", "face": -90},
            {"move": f"tomato_{k}", "to": {"in": "spider", "slot": SLOT}, "rat": "blancher", "on": "scoop", "dur": 0.15},
            {"rat": "blancher", "walk": "blanch_step", "via": ["range_front"], "clip": "carry_spider"},
            {"rat": "blancher", "do": "dip", "face": round(yaw_b, 2)},
            {"state": f"tomato_{k}", "to": "blanched", "rat": "blancher", "on": "lift"},
            {"rat": "blancher", "walk": "ice_spot", "via": ["range_front"], "clip": "carry_spider"},
            {"rat": "blancher", "do": "dip_ice", "face": round(yaw_i, 2)},
            {"move": f"tomato_{k}", "to": "ice_drop", "rat": "blancher", "on": "release", "dur": 0.2},
            {"sync": ["blancher", pe]},
            {"rat": pe, "pick": f"tomato_{k}"},
            {"rat": pe, "put": f"tomato_{k}", "at": "peel_tom"},
            {"rat": pe, "do": "peel", "at": "peel_spot", "face": f"tomato_{k}"},
            {"state": f"tomato_{k}", "to": "peeling", "rat": pe, "on": "peel"},
            {"state": f"skins_{k}", "to": "pile", "rat": pe, "on": "peel", "frac": 0.2},
            {"state": f"tomato_{k}", "to": "peeled", "rat": pe, "on": "grab"},
            {"move": f"skins_{k}", "to": {"in": "compost", "slot": [0.0, 0.03, 0.0]}, "rat": pe, "on": "flick", "dur": 0.6},
            {"state": "compost", "to": "full" if n == 2 else "scraps", "rat": pe, "on": "flick"},
            {"rat": pe, "pick": f"tomato_{k}"},
            {"rat": pe, "walk": f"put_stand_{k}"},
            {"rat": pe, "put": f"tomato_{k}", "at": f"cut_{k}", "clip": "put_board"},
        ]
    bl["steps"] += [{"rat": "blancher", "put": "spider", "at": "spider_rest"}]
    peel = {"id": "peel", "after": ["blanch"], "steps": [{"rat": "peeler_1", "home": True}, {"rat": "peeler_2", "home": True}],
            "note": "peeling runs inside 'blanch' (interleaved with the spider, synced per tomato); this task only sends the peelers home"}
    wedges = {"id": "wedges", "after": ["peel"], "steps": [{"rat": "chopper", "pick": "knife", "hand": "R"}]}
    for k in (3, 2, 1):
        wedges["steps"] += [{"rat": "chopper", "do": "wedge", "at": f"cut_stand_{k}", "face": f"tomato_{k}", "look": f"tomato_{k}"},
                            {"state": f"tomato_{k}", "to": "wedges", "rat": "chopper", "on": "cut3"},
                            {"move": f"tomato_{k}", "to": f"slide_{k}", "rat": "chopper", "on": "slide", "dur": 0.45}]
    wedges["steps"] += [{"rat": "chopper", "put": "knife", "at": "knife_rest_t"}]
    frag = {"note": "tomato unit fragment (score, blanch+shock+peel, wedges). Generated layout; clips in tools/blender/anim_clips_tomato.py. 'clip' on walk/put steps needs the director clip-override (requested); ignored until then.",
            "places": places, "objects": objects, "tasks": [score, bl, peel, wedges]}
    json.dump(frag, open(out, "w"), indent=1)
    print("FRAGMENT_OK", out)



if __name__ == "__main__" and "--check" in sys.argv:
    _check()
if __name__ == "__main__" and "--fragment" in sys.argv:
    _a = sys.argv[sys.argv.index("--fragment") + 1 :]
    _gen_fragment(_a[0] if _a else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "content", "scene", "animation", "tomato.json"))
