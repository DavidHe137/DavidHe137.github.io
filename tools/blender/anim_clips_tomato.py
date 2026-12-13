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
KNIFE_TIP = 0.0856     # chef's knife (props dyn_knife): grip -> tip
KNIFE_DROP = 0.018     # edge below the grip axis
KNIFE_L = -0.032       # socket_hand_L along the handle (behind the R grip)
BOARD_T = 0.042        # board top above the counter

# ---------------------------------------------------------------------------------
FPS = L.FPS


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
    c.poses([(f, {"face." + k: v for k, v in d.items()}) + ((m,) if m else ()) for f, d, m in keys])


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
    A = 0.0095  # half-length of a score stroke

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
        (33, {"tool": knife(ax(-A + 0.002), 33, H - 2, -0.002)}, FAST),               # draw back along the blade
        (36, {"tool": knife(ax(-A + 0.002), 34, H - 4, 0.005)}),              # pull-through
        (42, {"tool": knife(ax(0.0), 31, H + 2, 0.012)}, EASE),        # lift clear: the left hand turns the tomato
        (50, {"tool": knife(ax(A), 32, H, 0.007)}, EASE),
        (54, {"tool": knife(ax(A + 0.0015), 33, H, 0.0035)}, EASE),
        (57, {"tool": knife(ax(A), 34, H, -0.0015)}, HIT),                # bite 2
        (63, {"tool": knife(ax(-A + 0.002), 33, H - 2, -0.002)}, FAST),
        (66, {"tool": knife(ax(-A + 0.002), 34, H - 4, 0.005)}),
        (74, {"tool": knife(ax(0.0), 28, H + 4, 0.015)}, EASE),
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
        (37, {"arm.L": W(cup)}, EASE),
        (41, {"arm.L": W(turn0), "hand.L": (-30, -30, -10)}, EASE),
        (46, {"arm.L": W(cup + Vector(F(-0.004, -0.004, 0))), "hand.L": (-30, -40, -30)}, EASE),   # turn: drag toward the body
        (49, {"arm.L": W(cup)}, EASE),
        (57, {"arm.L": W(cup + Vector((0, 0, -0.0012)))}, HIT),
        (68, {"arm.L": W(cup), "curl.L": (45, 50, 55, 60)}, EASE),
        (78, {"arm.L": W(cup + Vector(F(0.004, -0.008, 0.012))), "curl.L": (30, 35, 40, 45)}, EASE),
        (96, {"arm.L": W(cup + Vector(F(0.006, -0.010, 0.016))), "hand.L": (-20, -30, -40), "curl.L": (20, 25, 30, 35)}, EASE),
    ])
    c.poses([(0, {"elbow.L": (1.0, 0.2, -0.6), "elbow.R": (-1.0, 0.4, -0.5), "curl.R": (70, 75, 80, 85)})])
    # body: hunched over the work, weight forward; lean in for each stroke, back to check
    hunch = {"hips.loc": (0.002, -0.006, CROUCH - 0.025), "hips": (16, 3, 4), "spine_01": (6, 1, 2), "spine_02": (4, 2, -3), "chest": (2, 3, -6), "neck": (-18, 4, 14), "head": (-22, 12, 16)}
    c.poses([
        (0, dict(hunch, **{"hips": (14, 1, 2), "head": (-24, 8, 12)}), EASE),
        (12, hunch, EASE),
        (24, dict(hunch, **{"hips.loc": (0.002, -0.0045, CROUCH - 0.0185)}), EASE),
        (27, dict(hunch, **{"hips.loc": (0.002, -0.005, CROUCH - 0.021), "chest": (6, 3, -7)}), HIT),
        (34, dict(hunch, **{"hips.loc": (0.002, -0.0035, CROUCH - 0.0195), "chest": (3, 3, -6)})),
        (44, dict(hunch, **{"hips": (18, 1, 0), "head": (-24, 4, 4)}), EASE),
        (54, dict(hunch, **{"hips.loc": (0.002, -0.0045, CROUCH - 0.0185)}), EASE),
        (57, dict(hunch, **{"hips.loc": (0.002, -0.005, CROUCH - 0.021), "chest": (6, 3, -7)}), HIT),
        (64, dict(hunch, **{"hips.loc": (0.002, -0.0035, CROUCH - 0.0195)})),
        (76, {"hips.loc": (0.002, -0.002, CROUCH - 0.021), "hips": (12, 2, 2), "spine_01": (3, 1, 1), "spine_02": (1, 1, 1), "chest": (-3, 2, 2), "neck": (-20, 2, 6), "head": (-26, 14, 10)}, EASE),
        (82, {"head": (-16, 12, 10), "neck": (-16, 2, 6)}, EASE),   # nod
        (86, {"head": (-25, 12, 10), "neck": (-19, 2, 6)}, EASE),
        (96, dict(hunch, **{"hips": (14, 1, 2), "head": (-24, 8, 12)}), EASE),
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
    c.extras["noBlink"] = [[0, 42 / FPS], [48 / FPS, 88 / FPS]]
    c.extras["station"] = dict(tomato=F(0, SCORE_FWD, 0), tomatoState="whole", stateAt={"scored": 60 / FPS})
    c.extras["scene"] = [dict(kind="tomato", at=F(0, SCORE_FWD, 0), states=[[0, "whole"], [60 / FPS, "scored"]])]
    c.extras["scene_check"] = [(F(0, SCORE_FWD, TOM_CZ), TOM_R - 0.004)]
    return c


CLIPS = [clip_score]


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
        frames = [int(x) for x in a["--frames"].split(",")] if "--frames" in a else sorted({int(k) for cur in [c.ch.get("tool")] if hasattr(cur, "f") for k in cur.f} | {0, c.length // 2})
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
            segs = []
            if p.tool is not None:
                segs.append(("tool", tp, tt))
            for s in ("L", "R"):
                if c.arm_mode[s] != "fk":
                    segs.append((s, P[f"forearm.{s}"], P[f"hand.{s}"] + (P[f"hand.{s}"] - P[f"forearm.{s}"]).normalized() * 0.012))
            clr = []
            for nm_, a_, b_ in segs:
                for cn, cc, rr in (("cran", cran, 0.030), ("muz", muz, 0.020), ("snout", snout, 0.013)):
                    d_ = _segdist(cc, a_, b_) - rr
                    if d_ < 0.006:
                        clr.append(f"{nm_}-{cn}={d_*1000:+.0f}mm")
            sc = c.extras.get("scene_check")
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


if __name__ == "__main__" and "--check" in sys.argv:
    _check()
