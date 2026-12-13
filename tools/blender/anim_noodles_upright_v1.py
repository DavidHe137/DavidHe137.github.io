"""Noodles unit clips (SPEC §18 recipe steps 4, 5, 7): scallions, noodles, draining, plating.

Rats: scallion_wash, scallion_cut, noodle_cook, plater, porter_a/porter_b (pot tip only).
Clips: rinse, slice, slice_scrape, drop_in, noodle_stir, tip_pot_a, tip_pot_b, portion,
ladle (scoop at the wok), ladle_pour (over a bowl), sprinkle_pinch, sprinkle.

Space: Blender armature axes, root at the feet, character faces -Y, left is +X, up is +Z.
Every reach-sensitive number is a named constant below (real rig, SPEC §20 may change it):
the shoulder joint sits at (±0.0165, 0.002, 0.095) and the wrist reaches ~0.038 from it.
Prop numbers come from props.glb (origin/claude/kitchen-props) and are noted where used;
the director places held tools from the exported tool frame (+Y tip, +Z spine; §16 via
director.PROP_AXES). Objects wielded as a whole (the pot, the dish) use the frame with
+Y = the object's up, so the node's own axes ride on it unchanged.

Run `blender -b --factory-startup -P tools/blender/anim_clips_noodles.py -- --check` to
print reach errors (hand target vs solved wrist) and tool-tip positions per clip.
"""
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from anim_common import *
from mathutils import Quaternion, Matrix
from anim_lib import E

# ---------------------------------------------------------------------------------
# rig + prop constants (metres)
# ---------------------------------------------------------------------------------
SH_L = (0.0165, 0.002, 0.095)        # shoulder joint (upper_arm head), left; mirror for right

# scallion bunch (stand-in until props builds dyn_scallion: grip at the root end, +Z to the greens)
BUNCH_LEN = 0.20
STREAM_FWD = 0.225                   # faucet stream ahead of the rinse spot (stream x -1.576, z -0.29)
LIP_FWD = 0.034                      # sink front lip ahead of the rinse spot

# small board / slicing (no dyn small board yet: board top = BT above the root)
BT = 0.0
SL_FWD = 0.058                       # bunch axis ahead of the root (lies across, along X)
SL_R = 0.008                         # bunch radius
KNIFE_EDGE = 0.018                   # dyn_knife: edge 0.018 below the grip axis, belly ~0.03 ahead
KNIFE_BELLY = 0.034
DISH_X, DISH_FWD = 0.070, 0.016      # little dishes beside the knees, right (whites) and left (greens)

# pot on its stand (stand top = rim - RIM; props stand_noodle_cook requested)
POT_FWD = 0.155                      # pot centre ahead of the stand-top root
POT_R = 0.108                        # prop_pot body radius (0.171 tall)
RIM = 0.085                          # rim above the root
WATER = 0.042                        # full-level water surface above the root (0.127 above pot base)
STICK_LEN = 0.25                     # dyn_chopsticks_long: tip 0.25 ahead of the grip

# pot tip (porters on a step STEP_H high beside the pot, one at each handle; pot tips about its
# bottom edge on the sink rim toward porter_a's left)
STEP_H = 0.060
TIP_DIST = 0.204                     # pot centre ahead of the porter root (handle tip at 0.151)
HANDLE_R, HANDLE_H = 0.145, 0.128    # prop_pot loop-handle grip bar (pot local)
TIP_MAX = 33.0                       # degrees: water pours past ~22, noodles slide at ~45

# colander / bowls / wok / ladle
COL_C = (0.100, -0.108)              # colander centre (left-front, rim at touching distance); rim 0.086, r 0.115
BOWL_C = (-0.120, -0.140)            # serving bowl (right-front) for portion; r 0.06, rim 0.057
WOK_FWD = 0.170                      # wok centre ahead of the ladle spot (rat on the range deck)
WOK_RIM = 0.121                      # wok rim above the deck
LADLE_STEP = 0.050                   # requested stand_ladle under the plater at the wok (rim then at chest height)
LADLE_LEN, LADLE_DROP = 0.200, 0.070 # dyn_ladle: cup centre 0.20 along, 0.07 below the handle axis
POUR_FWD = 0.215                     # bowl centre ahead for ladle_pour
BOWL_RIM = 0.057
SPR_FWD = 0.090                      # bowl centre ahead for sprinkle

GR = {"R": dict(offset=(0, 0, 0), roll=-90)}


# ---------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------
def tdir(yaw, pitch):
    """unit direction: yaw + turns left, pitch + tips up; (0,0) = straight ahead (-Y)"""
    y, p = math.radians(yaw), math.radians(pitch)
    return Vector((math.cos(p) * math.sin(y), -math.cos(p) * math.cos(y), math.sin(p)))


def aim(pos, d, roll=0.0, hint=(0, 0, 1)):
    d = Vector(d).normalized()
    h = Vector(hint)
    if roll:
        h = Quaternion(d, math.radians(roll)) @ h
    if abs(h.normalized().dot(d)) > 0.985:
        h = Vector((0, 1, 0))
    return tool_from_dir(tuple(pos), tuple(d), tuple(h))


def loopv(c):
    return c.length if c.loop else None


def tool_ypr(c, pos_keys, ang_keys, hint=(0, 0, 1)):
    """tool from a grip position curve and a (yaw, pitch, roll) curve"""
    P, A = Curve(pos_keys, loopv(c)), Curve(ang_keys, loopv(c))

    def f(fr):
        a = A(fr)
        return aim(P(fr), tdir(a[0], a[1]), a[2], hint)

    c.fn("tool", f)
    return P, A


def tool_ypr_cup(c, pos_keys, ang_keys, length, drop, hint=(0, 0, 1)):
    """like tool_ypr, but rolling the tool keeps the cup (length along, drop below the axis)
    where the unrolled cup would be: the hand drops and slides to compensate (ladle pours)."""
    P, A = Curve(pos_keys, loopv(c)), Curve(ang_keys, loopv(c))

    def zaxis(d, roll):
        h = Vector(hint)
        if roll:
            h = Quaternion(d, math.radians(roll)) @ h
        x = d.cross(h).normalized()
        return x.cross(d).normalized()

    def f(fr):
        a = A(fr)
        d = tdir(a[0], a[1])
        g = Vector(P(fr)) + (zaxis(d, a[2]) - zaxis(d, 0.0)) * drop
        return aim(g, d, a[2], hint)

    c.fn("tool", f)


def tool_tip(c, tip_keys, hint_keys, length, roll_keys=None):
    """tool from the wanted tip point and a hand-position hint: the grip slides along the
    hint->tip line so the tip lands exactly (long chopsticks)."""
    T, H = Curve(tip_keys, loopv(c)), Curve(hint_keys, loopv(c))
    Rl = Curve(roll_keys, loopv(c)) if roll_keys else (lambda fr: 0.0)

    def grip(fr):
        t, h = Vector(T(fr)), Vector(H(fr))
        d = (t - h).normalized()
        return t - d * length, d

    def f(fr):
        g, d = grip(fr)
        return aim(g, d, Rl(fr))

    c.fn("tool", f)
    c._grip = grip
    return grip


def body(**kw):
    """pose dict shortcut: body(hl=(..), hips=(..), sp=(..), ch=(..), nk=(..), hd=(..))"""
    m = {"hl": "hips.loc", "hips": "hips", "sp1": "spine_01", "sp2": "spine_02", "ch": "chest", "nk": "neck", "hd": "head"}
    out = {}
    for k, v in kw.items():
        if k == "sp":
            out["spine_01"] = v
            out["spine_02"] = v
        else:
            out[m[k]] = v
    return out


def feet(l, r):
    return {"foot.L": l, "foot.R": MF(r)}


def ears(l, r=None, l2=None, r2=None):
    r = l if r is None else r
    d = {"ear_01.L": l, "ear_01.R": ME(r)}
    if l2 is not None:
        d["ear_02.L"] = l2
        d["ear_02.R"] = ME(r2 if r2 is not None else l2)
    return d


def WL(p):
    return W_of("L", p)


def WR(p):
    return W_of("R", p)


def face(**kw):
    return {"face." + k: v for k, v in kw.items()}


def osc_keys(f0, f1, period, amp, decay=1.0, phase=1):
    """alternating keys from f0 to f1 (inclusive ends at 0) for shakes/shimmies"""
    ks = [(f0, 0.0)]
    n = int((f1 - f0) / (period / 2))
    for i in range(1, n):
        u = i / n
        ks.append((f0 + i * period / 2, phase * amp * (-1) ** (i + 1) * (1 - u) ** decay))
    ks.append((f1, 0.0))
    return ks


def add_osc(c, channel, base_keys_curve, osc, axis):
    """channel = keyed euler curve + scalar oscillation on one axis"""
    O = Curve([(f, v, "auto") for f, v in osc], None)

    def f(fr):
        b = list(base_keys_curve(fr))
        b[axis] += O(fr) if osc[0][0] <= fr <= osc[-1][0] else 0.0
        return tuple(b)

    c.fn(channel, f)


def key_curve(c, keys):
    return Curve(keys, loopv(c))


STAND = body(hl=(0, 0, CROUCH), hips=(3, 0, 0), sp=(2, 0, 0), ch=(0, 0, 0), nk=(-4, 0, 0), hd=(-4, 0, 0))
FEET = feet((0.004, 0.002, 0, 12, 0, 0), (0.004, -0.004, 0, 14, 0, 0))
HANG_L, HANG_R = ARM_HANG, MX(ARM_HANG)


# =================================================================================
# rinse (scallion_wash): toes curled over the sink's front lip, the bunch held like a
# hose by its white end. A bouquet hold → lean and swing the greens into the faucet
# stream → roll and rub them under the water → a splash in the face (recoil, ears pinned,
# blink, sputter) → back to rinsing → out, bouquet up → wet-dog shimmy that ripples from
# the hips to the head, ears and tail while the bunch whips → a pleased look at the bunch.
# =================================================================================
def clip_rinse():
    N = 180
    c = Clip("rinse", N)
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=-90), "L": dict(offset=(0, -0.014, 0.0), roll=-90)}
    c.tool_side, c.tool_name = "R", "scallion"
    G0 = (-0.004, -0.034, 0.070)   # ready: low at the chest, greens out to the right-front
    G1 = (-0.006, -0.042, 0.064)   # under the stream
    A0 = (-26, 10, 0)
    SW = 12  # swish yaw
    pk = [(0, G0, EASE), (10, add(G0, (0.002, 0.006, 0.004)), EASE), (20, add(G1, (0, 0, 0.004)), FAST), (23, add(G1, (0, 0, -0.003)), EASE)]
    ak = [(0, A0, EASE), (10, (-30, 6, 0), EASE), (20, (-4, -16, 0), FAST), (23, (-1, -10, 0), EASE)]
    for i, f in enumerate((30, 37, 45, 52)):
        sgn = 1 if i % 2 == 0 else -1
        pk.append((f, add(G1, (0.002 * sgn, 0, 0)), "auto"))
        ak.append((f, (sgn * SW, -12, sgn * 28), "auto"))
    pk += [(58, G1, EASE), (60, add(G1, (0, 0.002, 0.002)), FAST), (64, add(G1, (0.002, 0.010, 0.012)), FAST), (72, add(G1, (0, 0.006, 0.006))), (80, G1, EASE)]
    ak += [(58, (0, -12, 0), EASE), (60, (2, -8, 4), FAST), (64, (6, 0, 12), FAST), (72, (2, -8, 0)), (80, (0, -12, 0), EASE)]
    for i, f in enumerate((86, 93)):
        sgn = 1 if i % 2 == 0 else -1
        pk.append((f, add(G1, (0.002 * sgn, 0, 0)), "auto"))
        ak.append((f, (sgn * SW, -12, sgn * 24), "auto"))
    pk += [(100, add(G1, (-0.008, 0.004, 0.006)), EASE), (108, G0, EASE), (150, G0, EASE), (160, add(G0, (0.002, -0.002, 0.004)), EASE), (172, G0, EASE)]
    ak += [(100, (-10, -2, 0), EASE), (108, A0, EASE), (150, A0, EASE), (160, (-20, 22, 10), EASE), (172, A0, EASE)]
    tool_ypr(c, pk, ak)
    SH0, SH1, SHP = 108, 150, 10.5
    base_tool = c.ch["tool"]
    shake = Curve([(f, v, "auto") for f, v in osc_keys(SH0 + 2, SH1, SHP, 30, 1.3)], None)

    def tool_shimmy(fr):
        t = list(base_tool(fr))
        if SH0 + 2 <= fr <= SH1:
            q = E(0, 0, shake(fr)) @ E(*t[3:6])
            t[3:6] = [math.degrees(a) for a in q.to_euler("XYZ")]
            t[0] += -0.006 * shake(fr) / 30
        return tuple(t)

    c.fn("tool", tool_shimmy)
    c.poses([(0, {"gripw.L": 1.0, "arm.L": (-0.030, -0.022, 0.030), "hand.L": (-60, -20, -100)}), (59, {"gripw.L": 1.0}), (63, {"gripw.L": 0.0}, FAST), (76, {"gripw.L": 0.0}), (88, {"gripw.L": 1.0}, EASE)])
    c.poses([(0, {"grip.L": (0, -0.010, 0)}, EASE), (20, {"grip.L": (0, -0.014, 0)}, EASE), (30, {"grip.L": (0, -0.024, 0.001)}), (37, {"grip.L": (0, -0.014, 0)}), (45, {"grip.L": (0, -0.024, 0.001)}), (52, {"grip.L": (0, -0.014, 0)}),
             (86, {"grip.L": (0, -0.024, 0.001)}), (93, {"grip.L": (0, -0.014, 0)}), (108, {"grip.L": (0, -0.010, 0)}, EASE)])
    STAND0 = body(hl=(0.0, 0.002, CROUCH), hips=(8, 0, -4), sp=(3, 0, -2), ch=(0, 0, -2), nk=(-8, 0, 4), hd=(-10, -2, 8))
    LEAN = body(hl=(0.0, 0.005, CROUCH - 0.007), hips=(28, 0, 0), sp=(7, 0, 0), ch=(4, 0, 0), nk=(-18, 0, 0), hd=(-20, 0, 0))   # hips pushed back as counterweight
    c.poses(
        [
            (0, STAND0, EASE),
            (10, body(hl=(0.0, 0.006, CROUCH - 0.004), hips=(2, 0, -6), sp=(-1, 0, -2), ch=(-5, 0, -3), nk=(-4, 0, 2), hd=(-10, 0, 4)), EASE),
            (20, dict(LEAN, **body(hips=(31, 0, 0), hl=(0, 0.004, CROUCH - 0.009), nk=(-22, 0, 0), hd=(-26, 0, 0))), FAST),
            (25, LEAN, EASE),
            (37, dict(LEAN, **body(hd=(-18, 4, 6), hips=(28, 1, 3), ch=(4, 0, 3))), EASE),
            (52, dict(LEAN, **body(hd=(-21, -4, -6), hips=(28, -1, -3), ch=(4, 0, -3))), EASE),
            (58, LEAN, EASE),
            (60, body(hl=(0.0, 0.006, CROUCH - 0.010), hips=(30, 0, 0), ch=(8, 0, 0), nk=(-14, 0, 0), hd=(-10, 0, 0)), FAST),   # flinch: shoulders up, chin tucked
            (64, body(hl=(0.0, 0.014, CROUCH - 0.004), hips=(16, 0, 6), sp=(0, 0, 4), ch=(-10, 0, 8), nk=(-6, 0, 12), hd=(-24, -8, 26)), FAST),
            (72, body(hl=(0.0, 0.012, CROUCH - 0.004), hips=(14, 0, 4), ch=(-8, 0, 5), nk=(-8, 0, 6), hd=(-16, 4, 12))),
            (75, {"head": (-16, -4, 18)}),
            (78, {"head": (-16, 4, 6)}),
            (84, LEAN, EASE),
            (98, dict(LEAN, **body(hd=(-18, 2, 2))), EASE),
            (108, dict(STAND0, **body(hl=(0, 0.002, CROUCH - 0.003), ch=(-3, 0, -2))), EASE),
            (150, dict(STAND0, **body(hl=(0, 0.002, CROUCH - 0.003), ch=(-3, 0, -2))), EASE),
            (160, body(hl=(0, 0.002, CROUCH), hips=(6, 0, -6), sp=(2, 0, -3), ch=(-4, 2, -4), nk=(-10, 0, -4), hd=(-14, 10, -8)), EASE),
            (172, STAND0, EASE),
        ]
    )
    # the shimmy rides on the keyed body: the hips lead, each link up the chain later and bigger
    for ch_, amp, lag in (("hips", 10, 0), ("spine_01", 8, 0.8), ("spine_02", 9, 1.6), ("chest", 14, 2.4), ("neck", 10, 3.2), ("head", 18, 4.0)):
        cur = c.ch[ch_]
        add_osc(c, ch_, cur, [(f + lag, v * amp / 10.0) for f, v in osc_keys(SH0, SH1 - 4, SHP, 10, 1.2)], 2)
    hl_cur = c.ch["hips.loc"]
    O = Curve([(f, v, "auto") for f, v in osc_keys(SH0, SH1 - 4, SHP, 0.003, 1.2)], None)
    c.fn("hips.loc", lambda fr: tuple(a + (O(fr) if i == 0 and SH0 <= fr <= SH1 - 4 else 0) for i, a in enumerate(hl_cur(fr))))
    c.lags.update({"head": 1.2, "neck": 0.6})
    fL, fR = (0.006, -0.012, 0, 12, 0, 0), (0.006, 0.006, 0, 14, 0, 0)  # left foot forward
    r = lambda v, a, b=0: add(v, (0, 0, 0, 0, a, b))
    c.poses([(0, feet(fL, fR), EASE), (12, feet(fL, r(fR, -4))), (20, feet(fL, r(fR, 16, -6)), FAST), (58, feet(fL, r(fR, 16, -6))), (60, feet(fL, r(fR, 18, -6)), FAST),
             (64, feet(r(fL, -10, 6), fR), FAST), (74, feet(r(fL, -4, 2), fR)), (84, feet(fL, r(fR, 16, -6)), EASE), (100, feet(fL, r(fR, 8, -2))), (108, feet(fL, fR), EASE),
             (113, feet(r(fL, 10), fR)), (124, feet(fL, r(fR, 10))), (134, feet(r(fL, 8), fR)), (144, feet(fL, r(fR, 6))), (150, feet(fL, fR), EASE)])
    c.poses([(0, {"elbow.L": (0.8, 0.3, -1.0), "elbow.R": (-0.8, 0.3, -1.0), "curl.L": (70, 72, 76, 80), "curl.R": (78, 82, 86, 88)})])
    c.poses([(0, ears((0, 0, 0))), (20, ears((6, 0, -2))), (58, ears((4, 0, 0))), (60, ears((-12, 0, 4))), (64, ears((-36, 0, 12), (-32, 0, 12), (-22, 0, 0)), FAST), (80, ears((-8, 0, 4), None, (-4, 0, 0))), (96, ears((2, 0, 0), None, (0, 0, 0)))])
    eL, eR = c.ch["ear_01.L"], c.ch["ear_01.R"]
    add_osc(c, "ear_01.L", eL, [(f + 5, v) for f, v in osc_keys(SH0, SH1, SHP, 30, 0.9)], 2)
    add_osc(c, "ear_01.R", eR, [(f + 6, v) for f, v in osc_keys(SH0, SH1, SHP, 30, 0.9)], 2)
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (20, {"tail": (16, -4, 22, -6, 16, -10)}), (58, {"tail": (14, 4, 20, 8, 14, 16)}), (64, {"tail": (-14, 10, 4, 20, 0, 40)}, FAST), (84, {"tail": (14, -4, 20, -6, 14, -10)}), (108, {"tail": (-6, 0, 10, 0, 10, 0)})])
    tl = c.ch["tail"]
    T = Curve([(f + 4, v, "auto") for f, v in osc_keys(SH0, SH1, SHP, 34, 1.0)], None)
    c.fn("tail", lambda fr: tuple(x + (T(fr) * k if SH0 <= fr <= SH1 + 6 else 0) for x, k in zip(tl(fr), (0, 0.6, 0, 1.0, 0, 1.4))))
    c.tail_lag = 1.4
    w0 = {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}
    tw = lambda a: {"whiskers.L": (-a, 0, a * 0.6), "whiskers.R": (-a, 0, -a * 0.6), "nose": (-a * 0.8, 0, 0)}
    c.poses([(0, w0), (60, w0), (64, tw(18), FAST), (67, tw(4)), (70, tw(14), FAST), (74, w0, EASE), (160, w0), (162, tw(10), FAST), (165, w0, EASE)])
    c.poses(
        [
            (0, face(smile=0.3, brow_up=0.2, mouth_open=0.0, blink_L=0.0, blink_R=0.0, brow_angry=0.0, cheek_puff=0.0, sniff=0.0)),
            (20, face(smile=0.4, brow_up=0.35)),
            (28, face(smile=0.55, brow_up=0.2, blink_L=0.25, blink_R=0.25)),
            (58, face(smile=0.45)),
            (60, face(smile=0.1, blink_L=0.8, blink_R=0.8, brow_angry=0.3), FAST),
            (64, face(smile=0.0, blink_L=1.0, blink_R=1.0, mouth_open=0.35, brow_angry=0.5, brow_up=0.0, sniff=0.8), FAST),
            (70, face(mouth_open=0.15, sniff=0.2)),
            (74, face(blink_L=0.2, blink_R=0.7, cheek_puff=0.4, mouth_open=0.0)),
            (80, face(blink_L=0.0, blink_R=0.0, brow_angry=0.0, smile=0.55, cheek_puff=0.0, brow_up=0.3)),
            (108, face(smile=0.4, brow_up=0.2, blink_L=0.0, blink_R=0.0)),
            (112, face(blink_L=0.9, blink_R=0.9, smile=0.2, mouth_open=0.25, cheek_puff=0.3), FAST),
            (146, face(blink_L=0.85, blink_R=0.9, mouth_open=0.1, cheek_puff=0.2)),
            (152, face(blink_L=0.0, blink_R=0.0, smile=0.8, brow_up=0.6, mouth_open=0.0, cheek_puff=0.0)),
            (156, face(blink_L=0.9, blink_R=0.9), FAST), (159, face(blink_L=0.0, blink_R=0.0)),
            (172, face(smile=0.35, brow_up=0.2)),
        ]
    )
    c.events += [(22, "contact", {"what": "stream"}), (64, "splash", {}), (100, "lift", {}), (110, "shake", {})]
    c.extras["noBlink"] = [[58 / L.FPS, 82 / L.FPS], [108 / L.FPS, 160 / L.FPS]]
    c.extras.update(stream=STREAM_FWD, lip=LIP_FWD, bunch=BUNCH_LEN)
    return c


# =================================================================================
# slice (scallion_cut): knelt-crouch over the bunch lying across in front. The knife in the
# right hand tap-chops (lift heel, strike, stop dead on the board) 7 times, marching left
# while the clawed left hand steps back every other chop; then a feed: the claw slides
# back right along the bunch and the knife resets. Head nods with each chop (lagged).
# =================================================================================
SL_CUT0, SL_STEP = -0.012, 0.0032


def clip_slice():
    N = 60
    c = Clip("slice", N)
    c.arm_mode = {"L": "ik", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = dict(GR)
    c.tool_side, c.tool_name = "R", "knife"
    YAW = 24
    back = tdir(YAW, 0) * -KNIFE_BELLY

    def grip_at(x, up):
        return (x + back.x, -SL_FWD + back.y, BT + SL_R * 0.2 + KNIFE_EDGE + up)

    pk, ak = [], []
    chops = [3 + 7 * i for i in range(6)]
    for i, f in enumerate(chops):
        x = SL_CUT0 + SL_STEP * i
        pk += [(f, grip_at(x, 0.0), HIT), (f + 1.5, grip_at(x, 0.001), EASE), (f + 4.5, grip_at(x + SL_STEP * 0.5, 0.022), "auto")]
        ak += [(f, (YAW, -2, 0), HIT), (f + 1.5, (YAW, -2, 0), EASE), (f + 4.5, (YAW, 8, 0), "auto")]
    xe = SL_CUT0 + SL_STEP * 5
    pk += [(48, grip_at(xe, 0.016), EASE), (54, grip_at((xe + SL_CUT0) / 2, 0.018)), (58, grip_at(SL_CUT0, 0.012), EASE)]
    ak += [(48, (YAW, 6, 0), EASE), (54, (YAW + 4, 7, 0)), (58, (YAW, 5, 0), EASE)]
    pk.insert(0, (-1, grip_at(SL_CUT0, 0.011), "auto"))
    ak.insert(0, (-1, (YAW, 5, 0), "auto"))
    wrap = lambda ks: [((k[0] % N if k[0] >= 0 else k[0] + N),) + tuple(k[1:]) for k in ks]
    pk, ak = wrap(pk), wrap(ak)
    tool_ypr(c, pk, ak)
    # claw: fingertips on the bunch just left of the cut, knuckles to the blade; steps back
    claw = lambda x, up=0.0: WL((x + 0.020, -SL_FWD + 0.012, BT + SL_R + 0.012 + up))
    ck = [(0, claw(SL_CUT0), EASE)]
    for k, f in enumerate((10, 22, 34)):
        x = SL_CUT0 + SL_STEP * (2 * k + 2)
        ck += [(f, claw(x - SL_STEP * 2), EASE), (f + 2, claw(x - SL_STEP, 0.004)), (f + 4, claw(x), EASE)]
    ck += [(44, claw(xe), EASE), (48, claw(xe, 0.002)), (54, claw((xe + SL_CUT0) / 2, -0.001)), (59, claw(SL_CUT0), EASE)]
    c.key("arm.L", ck)
    c.poses([(0, {"hand.L": (40, 30, -100), "curl.L": (80, 85, 88, 90), "elbow.L": (1.0, 0.3, -0.4), "elbow.R": (-1.0, 0.6, -0.5), "curl.R": (78, 82, 86, 88)}),
             (44, {"curl.L": (80, 85, 88, 90)}), (48, {"curl.L": (40, 45, 50, 55)}), (56, {"curl.L": (80, 85, 88, 90)})])
    CR = body(hl=(0.0, 0.010, CROUCH - 0.020), hips=(28, -2, -8), sp=(9, 0, -3), ch=(6, -1, -4), nk=(-30, 0, 4), hd=(-36, 4, 8))
    bk = [(0, CR, EASE)]
    for i, f in enumerate(chops):
        bk += [(f, {"hips.loc": (0.0002 * i, 0.010, CROUCH - 0.0218), "chest": (8, -1, -4), "head": (-32, 4, 8)}, HIT), (f + 3, {"hips.loc": (0.0002 * i, 0.010, CROUCH - 0.0196), "chest": (5.5, -1, -4), "head": (-38, 4, 8)})]
    bk += [(48, dict(CR, **body(hl=(0.0015, 0.010, CROUCH - 0.018), ch=(5, 0, -2), hd=(-32, 0, 12))), EASE), (54, body(hl=(0.0008, 0.010, CROUCH - 0.020), hd=(-36, 6, 4)), EASE), (59, CR, EASE)]
    c.poses(bk)
    c.lags.update({"head": 1.4, "neck": 0.8, "chest": 0.5})
    kn = (0.4, -1, 0.5)
    c.poses([(0, feet((0.008, -0.004, 0, 18, -4, 0), (0.008, 0.006, 0, 22, -2, 0)))])
    c.poses([(0, {"knee.L": kn, "knee.R": MX(kn)})])
    tk = [(0, {"tail": (-8, 10, 12, 18, 10, 30)}, EASE), (24, {"tail": (-8, -6, 12, -12, 10, -20)}, EASE), (48, {"tail": (-8, 10, 12, 18, 10, 30)}, EASE)]
    c.poses(tk)
    c.tail_lag = 2.5
    c.poses([(0, ears((6, 0, 0), (2, 0, 0))), (24, ears((8, 0, -2), (4, 0, 2))), (48, ears((2, 0, 2), (-2, 0, 0)))])
    c.lags.update({"ear_01.L": 3, "ear_01.R": 4})
    c.poses([(0, face(brow_down=0.35, brow_angry=0.15, mouth_open=0.08, smile=0.1, blink_L=0.15, blink_R=0.15, cheek_puff=0.1)), (24, face(mouth_open=0.12, cheek_puff=0.2)), (48, face(brow_down=0.2, smile=0.25, cheek_puff=0.0, mouth_open=0.05)), (58, face(brow_down=0.35, smile=0.1, mouth_open=0.08))])
    c.events += [(f, "chop", {}) for f in chops]
    c.events.append((3, "contact", {"bone": "prop.R"}))
    c.extras.update(board=BT, bunchFwd=SL_FWD)
    return c


def clip_slice_scrape():
    """knife turned flat, slides under the white slices (the claw shepherds them on), scoops
    them across into the right dish with a tip; then the left hand cups the greens and sweeps
    them into the left dish; a little two-hand dust-off and a pleased straighten."""
    N = 96
    c = Clip("slice_scrape", N, loop=False)
    c.arm_mode = {"L": "ik", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = dict(GR)
    c.tool_side, c.tool_name = "R", "knife"
    YAW = 24
    back = tdir(YAW, 0) * -KNIFE_BELLY
    g0 = (SL_CUT0 + back.x, -SL_FWD + back.y, BT + SL_R * 0.2 + KNIFE_EDGE + 0.011)
    flat = (BT + 0.008)
    dishR = (-DISH_X, -DISH_FWD, BT + 0.030)
    tool_ypr(
        c,
        [(0, g0, EASE), (8, (SL_CUT0 + 0.006, -SL_FWD + 0.034, flat + 0.012), EASE), (14, (SL_CUT0 + 0.016, -SL_FWD + 0.034, flat + 0.010), EASE), (20, (SL_CUT0 - 0.004, -SL_FWD + 0.034, flat + 0.012)),
         (28, (dishR[0] + 0.026, -SL_FWD + 0.034, dishR[2] + 0.010), EASE), (34, (dishR[0] + 0.024, -SL_FWD + 0.036, dishR[2] + 0.012)), (38, (dishR[0] + 0.026, -SL_FWD + 0.036, dishR[2] + 0.010), FAST),
         (48, (-0.018, -0.018, 0.058), EASE), (96, (-0.020, -0.016, 0.056), EASE)],
        [(0, (YAW, 5, 0), EASE), (8, (-60, -14, 88), EASE), (14, (-70, -16, 92), EASE), (20, (-82, -14, 92)), (28, (-96, 2, 96), EASE), (34, (-100, 4, 140)), (38, (-98, 4, 110), FAST),
         (48, (6, -24, 0), EASE), (96, (6, -26, 0), EASE)],
    )
    cupL = lambda x, y, z: WL((x, y, z))
    c.key("arm.L", [(0, cupL(SL_CUT0 + 0.020, -SL_FWD + 0.012, BT + SL_R + 0.012), EASE), (10, cupL(SL_CUT0 + 0.034, -SL_FWD + 0.004, BT + 0.020), EASE), (16, cupL(SL_CUT0 + 0.020, -SL_FWD + 0.006, BT + 0.016), EASE),
                    (22, cupL(SL_CUT0 + 0.010, -SL_FWD + 0.010, BT + 0.026)), (36, cupL(0.026, -0.028, 0.050), EASE),
                    (46, cupL(0.010, -SL_FWD + 0.018, BT + 0.030), EASE), (52, cupL(0.018, -SL_FWD + 0.018, BT + 0.026), EASE), (60, cupL(DISH_X - 0.010, -DISH_FWD + 0.010, BT + 0.030)), (64, cupL(DISH_X - 0.006, -DISH_FWD + 0.012, BT + 0.036), FAST),
                    (72, cupL(0.020, -0.026, 0.064), EASE), (78, cupL(0.004, -0.030, 0.068), FAST), (82, cupL(0.010, -0.028, 0.066)), (86, cupL(0.004, -0.030, 0.068), FAST), (96, cupL(0.034, -0.010, 0.060), EASE)])
    c.poses([(0, {"hand.L": (40, 30, -100), "curl.L": (80, 85, 88, 90), "elbow.L": (1.0, 0.3, -0.4), "elbow.R": (-1.0, 0.6, -0.5), "curl.R": (78, 82, 86, 88)}),
             (10, {"hand.L": (50, 60, -60), "curl.L": (30, 35, 40, 45)}), (22, {"hand.L": (40, 40, -80)}), (46, {"hand.L": (60, 70, -40), "curl.L": (35, 40, 45, 50)}), (60, {"hand.L": (40, 80, -20)}), (64, {"hand.L": (30, 40, -10), "curl.L": (10, 10, 15, 20)}, FAST),
             (72, {"hand.L": (0, 40, -90)}), (96, {"hand.L": (0, 40, -90), "curl.L": (30, 35, 40, 45)})])
    CR = body(hl=(0.0, 0.010, CROUCH - 0.020), hips=(28, -2, -8), sp=(9, 0, -3), ch=(6, -1, -4), nk=(-30, 0, 4), hd=(-36, 4, 8))
    c.poses(
        [
            (0, CR, EASE),
            (14, dict(CR, **body(hl=(0.0, 0.010, CROUCH - 0.023), hips=(34, 0, -4), sp=(11, 0, -2), ch=(8, 0, -2), nk=(-30, 0, 0), hd=(-36, 0, 0))), EASE),
            (28, body(hl=(-0.002, 0.009, CROUCH - 0.019), hips=(28, -4, -18), sp=(9, -2, -8), ch=(6, -3, -10), nk=(-28, 0, -4), hd=(-32, -2, -10)), EASE),
            (36, body(hips=(28, -4, -20), ch=(6, -3, -12), hd=(-30, -2, -14)), EASE),
            (46, body(hl=(0.003, 0.010, CROUCH - 0.023), hips=(33, 5, 10), sp=(11, 2, 4), ch=(8, 3, 8), nk=(-30, 0, 4), hd=(-36, 4, 10)), EASE),
            (62, body(hl=(0.006, 0.009, CROUCH - 0.022), hips=(32, 7, 18), sp=(10, 3, 8), ch=(7, 4, 12), nk=(-28, 0, 4), hd=(-34, 4, 14)), EASE),
            (68, body(hl=(0.002, 0.009, CROUCH - 0.024), hips=(30, 2, 8), sp=(10, 1, 4), ch=(8, 1, 4), nk=(-24, 0, 2), hd=(-30, 2, 6)), EASE),
            (78, body(hl=(0.0, 0.002, CROUCH - 0.004), hips=(8, 0, 2), sp=(3, 0, 1), ch=(-1, 0, 1), nk=(-12, 0, 0), hd=(-18, 0, 2))),
            (84, body(hl=(0.0, 0.000, CROUCH + 0.001), hips=(2, 0, 0), sp=(0, 0, 0), ch=(-7, 0, 0), nk=(-6, 0, 0), hd=(-6, 4, 6)), FAST),
            (96, STAND, EASE),
        ]
    )
    c.lags.update({"head": 1.4, "chest": 0.6})
    kn = (0.4, -1, 0.5)
    fc = feet((0.008, -0.004, 0, 18, -4, 0), (0.008, 0.006, 0, 22, -2, 0))
    c.poses([(0, fc), (70, fc, EASE), (90, FEET, EASE)])
    c.poses([(0, {"knee.L": kn, "knee.R": MX(kn)}), (96, {"knee.L": (0.15, -1, 0.15), "knee.R": (-0.15, -1, 0.15)})])
    c.poses([(0, {"tail": (-8, 10, 12, 18, 10, 30)}, EASE), (30, {"tail": (-6, 14, 12, 24, 10, 40)}, EASE), (60, {"tail": (-6, -14, 12, -24, 10, -40)}, EASE), (86, {"tail": (-6, 10, 14, 20, 16, 50)}, EASE), (96, {"tail": (-6, 6, 10, 10, 10, 20)}, EASE)])
    c.tail_lag = 2.2
    c.poses([(0, ears((6, 0, 0))), (38, ears((-6, 0, 2)), FAST), (44, ears((6, 0, 0))), (64, ears((-6, 0, -2)), FAST), (70, ears((6, 0, 0))), (86, ears((10, 0, -4), (8, 0, -4)), EASE), (96, ears((0, 0, 0)))])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 3})
    c.poses([(0, face(brow_down=0.35, smile=0.1, mouth_open=0.08, blink_L=0.0, blink_R=0.0, brow_up=0.0)), (34, face(brow_down=0.2, smile=0.3, mouth_open=0.0)), (38, face(smile=0.45, brow_up=0.3), FAST), (60, face(smile=0.3, brow_up=0.0, brow_down=0.25)),
             (64, face(smile=0.55, brow_up=0.4, brow_down=0.0), FAST), (82, face(smile=0.8, brow_up=0.5, blink_L=0.5, blink_R=0.5)), (90, face(smile=0.6, blink_L=0.0, blink_R=0.0, brow_up=0.2))])
    c.events += [(38, "pour", {"what": "whites"}), (64, "pour2", {"what": "greens"}), (38, "contact", {})]
    c.extras.update(board=BT, dishes=dict(x=DISH_X, fwd=DISH_FWD))
    return c


# =================================================================================
# drop_in (noodle_cook on the stand at the pot): the bundle held level in both hands. Dip,
# rise on the toes and lift it over the rim, lean out over the pot, lower it with care
# (tongue out), let go (fingers splay), watch it fall, then the splash: a flinch back with
# hands up and eyes shut, a fanning hand in the steam, and a peek back over the rim with a
# satisfied nod.
# =================================================================================
def clip_drop_in():
    N = 120
    c = Clip("drop_in", N, loop=False)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    sp = 0.016
    H0 = (0.0, -0.040, 0.078)

    def both(p, s=sp):
        return {"arm.L": WL((p[0] + s, p[1], p[2])), "arm.R": WR((p[0] - s, p[1], p[2]))}

    c.poses(
        [
            (0, both(H0), EASE),
            (6, both((0.0, -0.034, 0.072)), EASE),
            (16, both((0.0, -0.044, 0.104))),
            (26, both((0.0, -0.058, 0.103)), EASE),
            (32, both((0.0, -0.062, 0.096)), EASE),
            (38, both((0.002, -0.062, 0.108)), EASE),
            (43, both((0.002, -0.062, 0.109)), EASE),
            (45, both((0.002, -0.060, 0.112), 0.022), FAST),
            (50, both((0.0, -0.054, 0.110), 0.024), EASE),
            (56, both((0.0, -0.052, 0.108), 0.024), EASE),
            (60, {"arm.L": WL((0.014, -0.010, 0.106)), "arm.R": WR((-0.012, -0.012, 0.110))}, FAST),
            (68, {"arm.L": WL((0.016, -0.010, 0.104)), "arm.R": WR((-0.016, -0.012, 0.104))}, EASE),
            (71, {"arm.R": WR((-0.030, -0.010, 0.098)), "arm.L": WL((0.030, -0.008, 0.096))}, FAST),
            (73, {"arm.R": WR((-0.028, -0.012, 0.104)), "arm.L": WL((0.028, -0.010, 0.102))}, FAST),
            (75, {"arm.R": WR((-0.030, -0.010, 0.098)), "arm.L": WL((0.030, -0.008, 0.096))}, FAST),
            (77, {"arm.R": WR((-0.028, -0.012, 0.104)), "arm.L": WL((0.028, -0.010, 0.102))}, FAST),
            (80, {"arm.R": WR((-0.026, -0.014, 0.096)), "arm.L": WL((0.022, -0.016, 0.092))}, EASE),
            (84, {"arm.L": WL((0.024, -0.044, RIM + 0.010)), "arm.R": WR((-0.024, -0.044, RIM + 0.010))}, EASE),
            (100, {"arm.L": WL((0.025, -0.044, RIM + 0.008)), "arm.R": WR((-0.025, -0.044, RIM + 0.008))}, EASE),
            (114, {"arm.L": HANG_L, "arm.R": HANG_R}, EASE),
        ]
    )
    c.poses(
        [
            (0, {"hand.L": (0, 40, -90), "hand.R": ME((0, 40, -90)), "curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75), "spread.L": 0, "spread.R": 0, "elbow.L": (1, 0.6, -0.6), "elbow.R": (-1, 0.6, -0.6)}),
            (43, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75), "spread.L": 0, "spread.R": 0}),
            (45, {"curl.L": (0, 0, 5, 5), "curl.R": (0, 0, 5, 5), "spread.L": 18, "spread.R": 18}, FAST),
            (56, {"curl.L": (10, 10, 15, 15), "curl.R": (10, 10, 15, 15), "hand.L": (0, 40, -90), "hand.R": ME((0, 40, -90))}),
            (60, {"hand.L": (-60, -20, -100), "hand.R": ME((-60, -20, -100)), "curl.L": (20, 15, 15, 20), "curl.R": (20, 15, 15, 20), "spread.L": 10, "spread.R": 10, "elbow.L": (1, 0, -0.6), "elbow.R": (-1, 0, -0.6)}, FAST),
            (70, {"hand.R": ME((-40, 20, -60))}), (74, {"hand.R": ME((-40, -40, -110))}), (78, {"hand.R": ME((-40, 20, -60))}),
            (84, {"hand.L": (20, 0, -80), "hand.R": ME((20, 0, -80)), "curl.L": (55, 60, 60, 65), "curl.R": (55, 60, 60, 65), "spread.L": 0, "spread.R": 0, "elbow.L": (1, 0.6, 0), "elbow.R": (-1, 0.6, 0)}, EASE),
            (114, {"hand.L": HAND_HANG, "hand.R": ME(HAND_HANG), "curl.L": (30, 40, 45, 55), "curl.R": (30, 40, 45, 55), "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)}, EASE),
        ]
    )
    c.poses(
        [
            (0, STAND, EASE),
            (6, body(hl=(0, 0.003, CROUCH - 0.007), hips=(10, 0, 0), sp=(4, 0, 0), ch=(3, 0, 0), nk=(-10, 0, 0), hd=(-12, 0, 0)), EASE),
            (16, body(hl=(0, -0.002, CROUCH + 0.004), hips=(6, 0, 0), sp=(2, 0, 0), ch=(-2, 0, 0), nk=(-8, 0, 0), hd=(-14, 0, 0))),
            (26, body(hl=(0, -0.006, CROUCH + 0.003), hips=(22, 0, 0), sp=(6, 0, 0), ch=(5, 0, 0), nk=(-18, 0, 0), hd=(-22, 0, 0)), EASE),
            (40, body(hl=(0.001, -0.007, CROUCH + 0.002), hips=(26, 1, 2), sp=(7, 0, 1), ch=(6, 0, 2), nk=(-20, 0, 0), hd=(-24, 4, 4)), EASE),
            (44, body(hl=(0.001, -0.006, CROUCH + 0.003), hips=(24, 0, 0), hd=(-26, 0, 0)), FAST),
            (56, body(hl=(0.0, -0.005, CROUCH + 0.002), hips=(22, 0, 0), ch=(4, 0, 0), hd=(-28, 0, 0)), EASE),
            (60, body(hl=(0.0, 0.009, CROUCH - 0.004), hips=(-4, 0, 6), sp=(-4, 0, 4), ch=(-12, 0, 8), nk=(0, 0, 10), hd=(-6, -8, 28)), FAST),
            (68, body(hl=(0.0, 0.010, CROUCH - 0.002), hips=(-4, 0, 5), ch=(-11, 0, 7), nk=(-1, 0, 9), hd=(-5, -7, 24)), EASE),
            (80, body(hl=(0.0, 0.006, CROUCH - 0.002), hips=(2, 0, 2), ch=(-6, 0, 4), hd=(-6, -4, 16)), EASE),
            (88, body(hl=(0, -0.004, CROUCH + 0.003), hips=(20, 0, 0), sp=(6, 0, 0), ch=(4, 0, 0), nk=(-16, 0, 0), hd=(-22, 2, -4)), EASE),
            (94, {"head": (-16, 2, -4), "neck": (-14, 0, 0)}, EASE),
            (98, {"head": (-24, 2, -4), "neck": (-16, 0, 0)}, EASE),
            (102, {"head": (-18, 4, -2)}, EASE),
            (114, STAND, EASE),
        ]
    )
    c.lags.update({"head": 1.3, "neck": 0.8, "chest": 0.6})
    st = lambda r: feet((0.004, 0.002, 0, 12, r, 0), (0.004, -0.004, 0, 14, r, 0))
    c.poses([(0, st(0)), (8, st(0), EASE), (16, st(14)), (40, st(12), EASE), (56, st(10)), (60, st(-8), FAST), (66, st(0), EASE), (86, st(8)), (104, st(0), EASE)])
    c.poses([(0, ears((0, 0, 0))), (16, ears((10, 0, -2))), (44, ears((14, 0, -4)), FAST), (56, ears((10, 0, -2))), (60, ears((-36, 0, 12), (-32, 0, 12), (-20, 0, 0)), FAST), (72, ears((-14, 0, 6), None, (-8, 0, 0))), (90, ears((8, 0, -2), None, (4, 0, 0))), (110, ears((0, 0, 0), None, (0, 0, 0)))])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.2, "ear_02.L": 2.5, "ear_02.R": 3})
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (16, {"tail": (10, -4, 18, -8, 14, -16)}), (44, {"tail": (12, 6, 20, 10, 16, 20)}), (60, {"tail": (-16, -10, 2, -20, 0, -40)}, FAST), (78, {"tail": (-4, 6, 10, 10, 10, 20)}), (100, {"tail": (-2, 12, 12, 20, 18, 50)}), (118, {"tail": (-6, 6, 10, 10, 10, 20)})])
    c.tail_lag = 1.6
    c.poses(
        [
            (0, face(smile=0.2, brow_up=0.1, mouth_open=0.0, blink_L=0.0, blink_R=0.0, brow_down=0.0, brow_angry=0.0, cheek_puff=0.0, sniff=0.0)),
            (16, face(brow_up=0.3, smile=0.1)),
            (30, face(brow_up=0.0, brow_down=0.4, mouth_open=0.12, smile=0.0)),
            (42, face(brow_down=0.5, mouth_open=0.15)),
            (45, face(brow_down=0.0, brow_up=0.6, mouth_open=0.25, smile=0.2), FAST),
            (56, face(brow_up=0.7, mouth_open=0.3)),
            (60, face(blink_L=1.0, blink_R=1.0, mouth_open=0.45, brow_angry=0.4, brow_up=0.0, smile=0.0, sniff=0.6), FAST),
            (70, face(blink_L=0.8, blink_R=0.9, mouth_open=0.2, sniff=0.3)),
            (74, face(cheek_puff=0.5, mouth_open=0.0)), (77, face(cheek_puff=0.0, mouth_open=0.3)),
            (84, face(blink_L=0.0, blink_R=0.0, brow_angry=0.0, brow_up=0.3, mouth_open=0.0, sniff=0.0)),
            (92, face(smile=0.5, brow_up=0.5)),
            (100, face(smile=0.85, brow_up=0.4, blink_L=0.4, blink_R=0.4)),
            (110, face(smile=0.4, brow_up=0.1, blink_L=0.0, blink_R=0.0)),
        ]
    )
    c.events += [(45, "release", {"hands": "LR"}), (58, "splash", {}), (60, "steam", {})]
    c.extras["noBlink"] = [[40 / L.FPS, 86 / L.FPS]]
    c.extras.update(grip="hands", hold=H0, pot=dict(fwd=POT_FWD, rim=RIM, radius=POT_R, water=WATER))
    return c


# =================================================================================
# noodle_stir (noodle_cook on the stand): long chopsticks in the right fist, angled steeply
# over the rim into the water, the left hand braced on the rim. One full swirl led by the
# pelvis (the far push slower), then a dig, and a slow heavy two-handed lift of the noodles
# to the surface (the left hand leaves the rim to help, lean back, cheeks puffed), a peek,
# and a drop with a small flinch at the splash; the left hand returns to the rim.
# =================================================================================
def clip_noodle_stir():
    N = 72
    c = Clip("noodle_stir", N)
    c.arm_mode = {"L": "ik", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = dict(GR)
    c.tool_side, c.tool_name = "R", "chopsticks_long"
    ang = [0, 60, 120, 180, 240, 300]
    fr = [0, 5, 11, 17, 23, 29]  # uneven: the far push is slower
    H0 = (-0.043, -0.030, 0.104)
    pk, ak = [], []
    for f, a in zip(fr, ang):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        pk.append((f, (H0[0] - 0.008 * ca, H0[1] + 0.006 * sa, H0[2] + 0.005 * sa), "auto"))
        ak.append((f, (23 + 10 * ca, -37 + 6 * sa, 0), "auto"))
    pk += [(35, pk[0][1], "auto"), (40, add(H0, (0.002, 0.002, -0.004)), EASE), (54, (-0.042, -0.018, 0.118)), (58, (-0.042, -0.016, 0.120), EASE), (61, (-0.034, -0.028, 0.110), HIT), (66, H0, EASE)]
    ak += [(35, ak[0][1], "auto"), (40, (21, -41, 0), EASE), (54, (22, -22, 0)), (58, (22, -20, 0), EASE), (61, (20, -33, 0), HIT), (66, ak[0][1], EASE)]
    tool_ypr(c, pk, ak)
    rimL = (0.030, -(POT_FWD - math.sqrt(POT_R ** 2 - 0.030 ** 2)) + 0.006, RIM + 0.007)
    c.poses([(0, {"arm.L": WL(rimL), "hand.L": (30, 0, -80), "curl.L": (50, 55, 60, 65), "elbow.L": (1, 0.6, -0.2), "elbow.R": (-1, 0.4, -0.6), "curl.R": (80, 84, 88, 90)}, EASE),
             (44, {"curl.L": (80, 84, 88, 90)}, EASE), (60, {"curl.L": (80, 84, 88, 90)}), (66, {"curl.L": (50, 55, 60, 65)}, EASE)])
    hl, hp, spk, chk, nkk, hdk = [], [], [], [], [], []
    for f, a in zip(fr, ang):
        s, co = math.sin(math.radians(a + 25)), math.cos(math.radians(a + 25))
        hl.append((f, (0.0028 * co, -0.004 - 0.0025 * s, CROUCH - 0.002 - 0.0012 * max(0, s)), "auto"))
        hp.append((f, (11 + 5 * s, -3 * co, -6 + 8 * co), "auto"))
        spk.append((f, (6 + 2 * s, -1 * co, -2 * co), "auto"))
        chk.append((f, (3 + 2 * s, -3 * co, -4 - 9 * co), "auto"))
        nkk.append((f, (-10 - 2 * s, 0, 3 * co), "auto"))
        hdk.append((f, (-14 - 1 * s, 2 * co, -4 * co), "auto"))
    lift = [(40, (0.0, -0.004, CROUCH - 0.009), (18, 0, 0), (7, 0, 0), (6, 0, 0), (-14, 0, 0), (-20, 0, 2), EASE),
            (54, (0.0, 0.003, CROUCH + 0.002), (10, 0, -2), (2, 0, -1), (-3, 0, -2), (-10, 0, 0), (-16, 2, 4), "auto"),
            (58, (0.0, 0.004, CROUCH + 0.003), (9, 0, -2), (1, 0, -1), (-4, 0, -2), (-12, 0, 0), (-20, 6, 6), EASE),
            (61, (0.0, -0.002, CROUCH - 0.003), (18, 0, 0), (5, 0, 0), (2, 0, 0), (-8, 0, 0), (-10, -4, 10), HIT)]
    for f, a, b, s_, ch_, nk_, hd_, m in lift:
        hl.append((f, a, m)); hp.append((f, b, m)); spk.append((f, s_, m)); chk.append((f, ch_, m)); nkk.append((f, nk_, m)); hdk.append((f, hd_, m))
    for L_ in (hl, hp, spk, chk, nkk, hdk):
        L_.append((35, L_[0][1], "auto"))
        L_.append((66, L_[0][1], EASE))
    c.key("hips.loc", hl); c.key("hips", hp); c.key("spine_01", spk); c.key("spine_02", spk); c.key("chest", chk); c.key("neck", nkk); c.key("head", hdk)
    c.lags.update({"spine_01": 0.8, "spine_02": 1.4, "chest": 2.0, "neck": 2.8, "head": 3.6})
    sL, sR = (0.004, 0.003, 0, 12, 0, 0), (0.004, -0.004, 0, 12, 0, 0)
    fk = []
    for f, a in zip(fr, ang):
        co = math.cos(math.radians(a + 25))
        fk.append((f, feet(sL[:4] + (max(0, -co) ** 2 * 8, 0), sR[:4] + (max(0, co) ** 2 * 8, 0)), "auto"))
    fk += [(35, fk[0][1], "auto"), (40, feet(sL[:4] + (4, 0), sR[:4] + (4, 0)), EASE), (52, feet(sL[:4] + (-6, 4), sR[:4] + (-8, 4))), (58, feet(sL[:4] + (-6, 4), sR[:4] + (-8, 4)), EASE), (62, feet(sL, sR), FAST), (66, fk[0][1], EASE)]
    c.poses(fk)
    c.poses([(0, {"tail": (-4, 10, 8, 16, 10, 26)}), (17, {"tail": (-4, -10, 8, -16, 10, -26)}), (35, {"tail": (-4, 10, 8, 16, 10, 26)}), (52, {"tail": (12, 0, 20, 0, 16, 10)}), (61, {"tail": (-12, -8, 4, -16, 0, -30)}, FAST), (70, {"tail": (-4, 10, 8, 16, 10, 26)})])
    c.tail_lag = 1.8
    c.poses([(0, ears((2, 0, 0))), (17, ears((6, 0, -2), (2, 0, 2))), (35, ears((2, 0, 0))), (52, ears((-8, 0, 4))), (61, ears((-20, 0, 8)), FAST), (68, ears((2, 0, 0)))])
    c.lags.update({"ear_01.L": 2.5, "ear_01.R": 3.2})
    c.poses([(0, face(smile=0.3, brow_up=0.1, cheek_puff=0.0, mouth_open=0.0, blink_L=0.0, blink_R=0.0, brow_angry=0.0)), (17, face(smile=0.4)), (35, face(smile=0.3)), (42, face(brow_angry=0.4, cheek_puff=0.4, smile=0.0)), (52, face(cheek_puff=0.8, brow_angry=0.5)),
             (58, face(cheek_puff=0.2, brow_angry=0.0, brow_up=0.5, smile=0.3)), (61, face(blink_L=0.9, blink_R=0.9, mouth_open=0.25, brow_up=0.0, cheek_puff=0.0), FAST), (66, face(blink_L=0.0, blink_R=0.0, mouth_open=0.0, smile=0.4)), (71, face(smile=0.3))])
    c.events += [(54, "lift", {}), (61, "splash", {})]
    c.extras["noBlink"] = [[58 / L.FPS, 66 / L.FPS]]
    c.extras.update(pot=dict(fwd=POT_FWD, rim=RIM, radius=POT_R, water=WATER), stickLen=STICK_LEN)
    return c



# =================================================================================
# tip_pot_a / tip_pot_b: porter_a and porter_b face each other across the pot, each on a low
# step at a handle, standing a half-travel toward the sink so the handle swings past them.
# Settle the grip, eye contact and a "ready" nod, wind up (squat, trunk twisted away),
# HEAVE: the pot rocks onto its bottom edge on the sink rim and tips toward porter_a's left
# while the trunks unwind after it and the weight crosses onto the sink-side foot; the pour
# (steam burst: heads snap away, eyes squeezed, ears pinned, chests pull back); two shakes
# for the last noodles; a slow, braced rock back upright; CLUNK; let go, wipe the brow, a
# shared smile. porter_a's clip carries the pot frame (tool 'pot', +Y = pot up); _b mirrors.
# =================================================================================
TIP_N = 168
TIP_XOFF = 0.046   # the porter stands this far toward the sink from the handle's rest spot


def tip_theta():
    return Curve([(0, 0.0), (34, 0.0, EASE), (44, 14.0), (56, 28.0), (74, TIP_MAX, EASE), (82, TIP_MAX - 1), (85, TIP_MAX + 4, FAST), (89, TIP_MAX - 2), (93, TIP_MAX + 3, FAST), (100, TIP_MAX, EASE),
                  (118, 15.0), (127, 0.0, HIT), (130, 0.6), (133, 0.0, EASE)], None)


def pot_frame(th):
    """pot base frame in porter_a root space for tilt th (deg): tips about the bottom edge on
    porter_a's left (+X), toward the sink."""
    R = E(0, th, 0)
    pivot = Vector((POT_R - TIP_XOFF, -TIP_DIST, -STEP_H))
    base = pivot + R @ Vector((-POT_R, 0, 0))
    return base, R


def handle_pt(th, up=0.0):
    base, R = pot_frame(th)
    return base + R @ Vector((0.0, HANDLE_R - 0.004, HANDLE_H + up))


def clip_tip_pot(side="a"):
    N = TIP_N
    c = Clip("tip_pot_" + side, N, loop=False)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    TH = tip_theta()
    if side == "a":
        c.tool_side, c.tool_name = "R", "pot"

        def tool(fr):
            base, R = pot_frame(TH(fr))
            return aim(base, R @ Vector((0, 0, 1)), 0.0, tuple(R @ Vector((1, 0, 0))))

        c.fn("tool", tool)

    def hand_on(sideh, fr):
        p = handle_pt(TH(fr), 0.007 if sideh == "L" else -0.007)
        return p + Vector((0.003 if sideh == "L" else -0.003, 0.008, 0.0))

    hangL = Vector(add(ARM_HANG, (0.0545, 0.002, 0.095)))
    hangR = Vector(add(MX(ARM_HANG), (-0.0545, 0.002, 0.095)))
    brow = Vector((0.002, -0.022, 0.116))
    sm = lambda k: k * k * (3 - 2 * k)

    def armL(fr):
        if fr <= 130:
            p = hand_on("L", fr)
        elif fr <= 140:
            k = sm((fr - 130) / 10)
            p = hand_on("L", 130).lerp(Vector((0.024, -0.012, 0.104)), k)
        elif fr <= 148:
            p = Vector((0.024, -0.012, 0.104)).lerp(brow + Vector((0.016, 0, 0)), sm((fr - 140) / 8))
        elif fr <= 154:
            p = (brow + Vector((0.016, 0, 0))).lerp(brow + Vector((-0.016, 0.002, 0)), sm((fr - 148) / 6))
        else:
            p = (brow + Vector((-0.016, 0.002, 0))).lerp(hangL, sm(min(1, (fr - 154) / 14)))
        return W_of("L", tuple(p))

    def armR(fr):
        p = hand_on("R", fr)
        if fr > 130:
            p = p.lerp(hangR, sm(min(1.0, (fr - 130) / 22)))
        return W_of("R", tuple(p))

    c.fn("arm.L", armL)
    c.fn("arm.R", armR)
    c.poses([(0, {"hand.L": (0, -70, -90), "hand.R": ME((0, -60, -90)), "curl.L": (82, 86, 88, 90), "curl.R": (82, 86, 88, 90), "elbow.L": (0.8, 0.8, -0.6), "elbow.R": (-0.8, 0.8, -0.6)}),
             (6, {"curl.L": (70, 74, 78, 82)}), (8, {"curl.L": (86, 88, 90, 90)}, FAST), (10, {"curl.R": (70, 74, 78, 82)}), (12, {"curl.R": (86, 88, 90, 90)}, FAST),
             (128, {"curl.L": (86, 88, 90, 90), "curl.R": (86, 88, 90, 90), "hand.L": (0, -70, -90), "hand.R": ME((0, -60, -90))}), (136, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)}),
             (144, {"hand.L": (-80, 20, -150), "curl.L": (10, 10, 15, 20), "elbow.L": (0.6, 0.4, -1.0)}), (154, {"hand.L": (-80, 40, -170)}), (168, {"hand.L": HAND_HANG, "hand.R": ME(HAND_HANG), "curl.L": (30, 40, 45, 55), "curl.R": (30, 40, 45, 55), "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)}, EASE)])
    GR0 = body(hl=(-0.010, -0.010, CROUCH - 0.006), hips=(24, 2, -16), sp=(7, 1, -6), ch=(5, 1, -8), nk=(-14, 0, 8), hd=(-16, 0, 12))
    c.poses(
        [
            (0, GR0, EASE),
            (8, {"head": (-6, -4, 22), "neck": (-4, 0, 10)}, EASE),          # glance at the partner
            (14, {"head": (-14, 0, 14), "neck": (-10, 0, 8)}, FAST),           # nod
            (18, {"head": (-6, 0, 12), "neck": (-6, 0, 8)}, EASE),
            (22, {"head": (-12, 0, 12)}, FAST),
            (34, body(hl=(-0.012, -0.008, CROUCH - 0.015), hips=(30, 3, -20), sp=(8, 1, -8), ch=(6, 1, -9), nk=(-12, 0, 8), hd=(-14, -2, 12)), EASE),
            (44, body(hl=(-0.002, -0.012, CROUCH + 0.003), hips=(18, -3, -4), sp=(3, -1, -2), ch=(2, -2, -2), nk=(-6, -2, -8), hd=(-8, -6, -18)), FAST),
            (56, body(hl=(0.020, -0.013, CROUCH + 0.004), hips=(20, 6, 10), sp=(3, 3, 5), ch=(0, 3, 7), nk=(-6, -4, -10), hd=(-8, -8, -24))),
            (62, body(hl=(0.024, -0.017, CROUCH + 0.003), hips=(23, 6, 12), sp=(2, 3, 6), ch=(-3, 2, 8), nk=(-2, -6, -12), hd=(-4, -12, -34)), FAST),
            (74, body(hl=(0.028, -0.019, CROUCH + 0.004), hips=(25, 7, 14), sp=(3, 3, 6), ch=(-2, 2, 8), nk=(-2, -6, -10), hd=(-6, -10, -26)), EASE),
            (85, {"hips.loc": (0.030, -0.017, CROUCH + 0.001), "chest": (-1, 2, 10), "head": (-8, -8, -22)}, FAST),
            (89, {"hips.loc": (0.028, -0.016, CROUCH + 0.004), "chest": (-4, 2, 8)}),
            (93, {"hips.loc": (0.030, -0.017, CROUCH + 0.001), "chest": (-1, 2, 10), "head": (-8, -6, -16)}, FAST),
            (100, body(hl=(0.027, -0.019, CROUCH + 0.003), hips=(25, 6, 12), sp=(3, 3, 6), ch=(1, 2, 8), nk=(-6, -2, -4), hd=(-10, -2, -8)), EASE),
            (118, body(hl=(0.004, -0.010, CROUCH - 0.006), hips=(18, 2, -6), sp=(-2, 0, -4), ch=(-6, 0, -6), nk=(-4, 0, 4), hd=(-8, 0, 6))),
            (127, body(hl=(-0.010, -0.010, CROUCH - 0.012), hips=(26, 2, -14), sp=(6, 1, -6), ch=(5, 1, -7), nk=(-10, 0, 6), hd=(-8, 0, 10)), HIT),
            (133, body(hl=(-0.009, -0.009, CROUCH - 0.007), hips=(22, 2, -14), ch=(3, 1, -7), hd=(-12, 0, 10)), EASE),
            (146, body(hl=(-0.002, 0.001, CROUCH - 0.001), hips=(2, 0, -4), sp=(0, 0, -2), ch=(-8, 0, -2), nk=(-2, 0, 2), hd=(-14, 4, 8)), EASE),
            (156, body(hl=(0.0, 0.0, CROUCH), hips=(3, 0, 0), sp=(1, 0, 0), ch=(-4, 0, 0), nk=(-4, 0, 0), hd=(-6, -6, 14)), EASE),
            (168, dict(STAND, **body(hd=(-6, -3, 8))), EASE),
        ]
    )
    c.lags.update({"head": 1.6, "neck": 0.8, "chest": 0.6})
    # wide planted stance; the weight crosses from the right foot to the left (sink side) and back
    fl = lambda r, t=0.0: (0.010, 0.002, 0, 10, r, t)
    fr_ = lambda r, t=0.0: (0.010, -0.002, 0, 10, r, t)
    c.poses([
        (0, feet(fl(8, -4), fr_(0))),
        (30, feet(fl(8, -4), fr_(0)), EASE),
        (34, feet(fl(4, -2), fr_(-4)), EASE),
        (44, feet(fl(0), fr_(14, -6)), FAST),
        (56, feet(fl(-4), fr_(20, -8))),
        (74, feet(fl(-6), fr_(22, -8)), EASE),
        (100, feet(fl(-6), fr_(20, -8)), EASE),
        (118, feet(fl(4), fr_(4))),
        (127, feet(fl(8, -4), fr_(-6)), HIT),
        (140, feet(fl(4), fr_(0)), EASE),
        (168, feet(fl(0), fr_(0)), EASE),
    ])
    c.poses([(0, {"tail": (-4, 6, 10, 10, 10, 20)}), (34, {"tail": (10, 0, 18, 0, 14, 0)}, EASE), (44, {"tail": (-8, -12, 6, -20, 4, -30)}, FAST), (62, {"tail": (-12, 16, 4, 30, 4, 50)}, FAST), (100, {"tail": (-4, 10, 10, 18, 10, 30)}), (127, {"tail": (14, -6, 20, -10, 16, -20)}, HIT), (140, {"tail": (-6, 6, 10, 10, 10, 20)}), (156, {"tail": (-4, 14, 14, 26, 20, 60)}), (168, {"tail": (-6, 6, 10, 10, 10, 20)})])
    c.tail_lag = 1.6
    c.poses([(0, ears((0, 0, 0))), (14, ears((8, 0, 0))), (34, ears((-6, 0, 2))), (44, ears((12, 0, -4))), (62, ears((-38, 0, 14), (-30, 0, 10), (-24, 0, 0)), FAST), (100, ears((-10, 0, 4), None, (-6, 0, 0))), (127, ears((16, 0, -4), None, (10, 0, 0)), HIT), (138, ears((0, 0, 0), None, (0, 0, 0))), (156, ears((6, 0, -2)))])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.2, "ear_02.L": 2.4, "ear_02.R": 3})
    w0 = {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}
    tw = lambda a: {"whiskers.L": (-a, 0, a * 0.6), "whiskers.R": (-a, 0, -a * 0.6), "nose": (-a * 0.8, 0, 0)}
    c.poses([(0, w0), (60, w0), (63, tw(16), FAST), (67, tw(4)), (70, tw(12), FAST), (76, w0, EASE)])
    c.poses(
        [
            (0, face(smile=0.15, brow_up=0.0, brow_angry=0.0, cheek_puff=0.0, mouth_open=0.0, blink_L=0.0, blink_R=0.0, sniff=0.0)),
            (8, face(brow_up=0.5, smile=0.35)),
            (14, face(brow_up=0.2, smile=0.5, mouth_open=0.2)),
            (20, face(mouth_open=0.0)),
            (30, face(brow_angry=0.5, cheek_puff=0.4, smile=0.0, brow_up=0.0)),
            (44, face(brow_angry=0.7, cheek_puff=0.0, mouth_open=0.5), FAST),
            (56, face(brow_angry=0.6, mouth_open=0.3, cheek_puff=0.3)),
            (62, face(blink_L=1.0, blink_R=1.0, mouth_open=0.4, brow_angry=0.8, sniff=0.7, cheek_puff=0.0), FAST),
            (80, face(blink_L=0.9, blink_R=1.0, mouth_open=0.2, sniff=0.3)),
            (85, face(cheek_puff=0.7, mouth_open=0.0), FAST), (89, face(cheek_puff=0.2)), (93, face(cheek_puff=0.7), FAST),
            (100, face(blink_L=0.3, blink_R=0.4, cheek_puff=0.3, sniff=0.0, brow_angry=0.6)),
            (118, face(blink_L=0.0, blink_R=0.0, cheek_puff=0.6, brow_angry=0.7)),
            (127, face(cheek_puff=0.0, mouth_open=0.5, brow_angry=0.0, brow_up=0.6), HIT),
            (136, face(mouth_open=0.6, brow_up=0.4, blink_L=0.6, blink_R=0.6)),
            (146, face(mouth_open=0.1, blink_L=0.0, blink_R=0.0, smile=0.5, brow_up=0.5)),
            (156, face(smile=0.9, brow_up=0.6)),
            (168, face(smile=0.4, brow_up=0.1)),
        ]
    )
    c.events += [(44, "heave", {}), (54, "pour", {}), (60, "steam", {}), (72, "release", {"what": "noodles"}), (127, "contact", {"what": "pot"})]
    c.extras["noBlink"] = [[58 / L.FPS, 104 / L.FPS]]
    c.extras.update(pot=dict(dist=TIP_DIST, xoff=TIP_XOFF, radius=POT_R, step=STEP_H, tipMax=TIP_MAX, handle=[HANDLE_R, HANDLE_H]))
    c.extras["potTilt"] = [round(TH(f), 2) for f in range(N + 1)]
    if side == "b":
        mirror_clip(c)
        c.tool_side = None
        # porter_b is the "pusher": same hands on the shared pot, but it drives from lower hips
        # and leans in (a pulls back), turns away from the steam 3 frames earlier, tail higher
        eff = Curve([(0, 0.0), (32, 0.0, EASE), (44, 1.0), (118, 1.0), (130, 0.0, EASE)], None)
        hl0, hp0, hd0, tl0 = c.ch["hips.loc"], c.ch["hips"], c.ch["head"], c.ch["tail"]
        c.fn("hips.loc", lambda fr: tuple(a + b * eff(fr) for a, b in zip(hl0(fr), (0.0, -0.004, -0.004))))
        c.fn("hips", lambda fr: tuple(a + b * eff(fr) for a, b in zip(hp0(fr), (6, 0, 0))))
        c.fn("head", lambda fr: hd0(min(fr + 3, N) if 50 <= fr <= 110 else fr))
        c.fn("tail", lambda fr: tuple(a + b * eff(fr) for a, b in zip(tl0(fr), (-10, 0, 6, 0, 10, 0))))
    return c



def mirror_clip(c):
    """mirror every channel of a clip across X (L<->R): positions MX, eulers ME, feet MF."""
    old = dict(c.ch)
    new = {}
    swap = lambda n: n.replace(".L", ".~").replace(".R", ".L").replace(".~", ".R")

    def wrap(fn, kind):
        if kind == "pos":
            return lambda fr: MX(fn(fr))
        if kind == "eul":
            return lambda fr: ME(fn(fr))
        if kind == "foot":
            return lambda fr: MF(fn(fr))
        if kind == "tail":
            return lambda fr: (lambda v: (v[0], -v[1], v[2], -v[3], v[4], -v[5]))(fn(fr))
        return fn

    for n, fn in old.items():
        m = swap(n)
        if n == "tool":
            continue
        if n.startswith("arm.") or n.startswith("elbow.") or n.startswith("knee.") or n == "hips.loc":
            new[m] = wrap(fn, "pos")
        elif n.startswith("foot."):
            new[m] = wrap(fn, "foot")
        elif n == "tail":
            new[m] = wrap(fn, "tail")
        elif n.startswith("curl.") or n.startswith("spread.") or n.startswith("grip"):
            new[m] = fn
        else:
            new[m] = wrap(fn, "eul")
    c.ch = new
    c.lags = {swap(k): v for k, v in c.lags.items()}
    fc = dict(c.face)
    for k in list(fc):
        if k.endswith("_L") or k.endswith("_R"):
            c.face[k[:-1] + ("R" if k.endswith("_L") else "L")] = fc[k]


def clip_tip_pot_a():
    return clip_tip_pot("a")


def clip_tip_pot_b():
    return clip_tip_pot("b")


# =================================================================================
# portion (plater, the colander close at its left-front, a bowl at its right-front): the
# long chopsticks dive steeply into the far side of the colander, twist-grab a clump, a slow
# heavy lift (the trunk leans back), swing across with a body turn, lower into the bowl, a
# jiggle release and a tuck-tap to tidy the nest. One-shot, one bowl.
# =================================================================================
def clip_portion():
    N = 90
    c = Clip("portion", N, loop=False)
    c.arm_mode = {"L": "ik", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = dict(GR)
    c.tool_side, c.tool_name = "R", "chopsticks_long"
    C, B = COL_C, BOWL_C
    cin = (C[0] + 0.050, C[1] - 0.057, 0.035)
    bin_ = (B[0] - 0.035, B[1] - 0.045, 0.020)
    rest_t, rest_h = (0.040, -0.215, 0.040), (-0.036, -0.016, 0.096)
    Hc = (-0.026, -0.020, 0.104)
    Hb = (-0.048, -0.008, 0.104)
    tool_tip(
        c,
        [(0, rest_t, EASE), (10, (0.170, -0.180, 0.100)), (16, add(cin, (0.006, -0.006, 0.014))), (19, cin, EASE), (24, add(cin, (0.004, -0.003, -0.002)), EASE),
         (36, (0.150, -0.172, 0.108)), (42, (0.148, -0.176, 0.116), EASE), (48, (-0.030, -0.245, 0.030)), (54, (-0.175, -0.200, 0.050)), (60, add(bin_, (0, 0, 0.012)), EASE),
         (63, add(bin_, (0.004, 0, 0.004))), (65, add(bin_, (-0.004, 0, 0.006))), (67, add(bin_, (0.003, 0, 0.004))), (70, (-0.165, -0.200, 0.058), EASE), (76, (-0.160, -0.194, 0.032), FAST), (80, (-0.168, -0.206, 0.074)), (90, rest_t, EASE)],
        [(0, rest_h, EASE), (10, Hc), (19, add(Hc, (0, 0, -0.002)), EASE), (24, Hc, EASE), (42, add(Hc, (-0.002, 0.004, 0.004)), EASE), (54, Hb), (60, Hb, EASE), (70, Hb, EASE), (90, rest_h, EASE)],
        STICK_LEN,
        [(0, 0.0), (19, 0.0), (24, 40.0, EASE), (42, 40.0), (60, 20.0), (63, 0.0), (90, 0.0, EASE)],
    )
    c.poses([(0, {"arm.L": HANG_L, "hand.L": HAND_HANG, "curl.L": (30, 40, 45, 55), "elbow.L": ELBOW_BACK, "elbow.R": (-1, 0.4, -0.6), "curl.R": (80, 84, 88, 90)}),
             (12, {"arm.L": WL((0.042, -0.020, 0.070)), "hand.L": (0, 30, -40), "curl.L": (20, 25, 30, 35)}, EASE),
             (36, {"arm.L": WL((0.044, -0.014, 0.074)), "curl.L": (50, 55, 60, 65)}, EASE),
             (54, {"arm.L": WL((0.030, -0.024, 0.066)), "hand.L": (0, 40, -90), "curl.L": (30, 35, 40, 45)}, EASE),
             (74, {"arm.L": WL((0.010, -0.034, 0.066))}, EASE), (77, {"arm.L": WL((0.008, -0.038, 0.060)), "curl.L": (10, 10, 15, 20)}, FAST), (80, {"arm.L": WL((0.010, -0.034, 0.066))}),
             (90, {"arm.L": HANG_L, "hand.L": HAND_HANG, "curl.L": (30, 40, 45, 55)}, EASE)])
    c.poses(
        [
            (0, STAND, EASE),
            (12, body(hl=(0.004, -0.005, CROUCH - 0.002), hips=(9, 4, 8), sp=(3, 2, 4), ch=(2, 2, 5), nk=(-12, 0, 8), hd=(-22, 4, 14)), EASE),
            (19, body(hl=(0.005, -0.006, CROUCH - 0.003), hips=(11, 4, 9), sp=(4, 2, 4), ch=(3, 2, 5), nk=(-14, 0, 8), hd=(-26, 4, 14)), EASE),
            (36, body(hl=(0.002, 0.005, CROUCH - 0.004), hips=(4, 3, 12), sp=(0, 2, 6), ch=(-4, 2, 7), nk=(-6, 0, 4), hd=(-12, 2, 8))),
            (42, body(hl=(0.001, 0.006, CROUCH - 0.004), hips=(2, 3, 9), ch=(-6, 2, 6), hd=(-10, 2, 4)), EASE),
            (54, body(hl=(-0.004, -0.002, CROUCH - 0.002), hips=(10, -4, -14), sp=(4, -2, -7), ch=(3, -2, -9), nk=(-12, 0, -6), hd=(-20, -4, -10))),
            (60, body(hl=(-0.005, -0.003, CROUCH - 0.004), hips=(13, -4, -16), sp=(5, -2, -7), ch=(4, -2, -9), nk=(-14, 0, -6), hd=(-24, -4, -10)), EASE),
            (70, {"head": (-20, -2, -8)}, EASE),
            (77, body(hl=(-0.004, -0.004, CROUCH - 0.005), hips=(15, -4, -13), ch=(5, -2, -8), hd=(-26, -2, -6)), FAST),
            (90, STAND, EASE),
        ]
    )
    c.lags.update({"head": 1.5, "neck": 0.8, "chest": 0.6})
    st = feet((0.006, 0.002, 0, 14, 0, 0), (0.006, -0.002, 0, 14, 0, 0))
    c.poses([(0, st), (12, feet((0.006, 0.002, 0, 14, 0, 0), (0.006, -0.002, 0, 14, 10, 0))), (36, feet((0.006, 0.002, 0, 14, -6, 4), (0.006, -0.002, 0, 14, -6, 4))), (54, feet((0.006, 0.002, 0, 14, 10, 0), (0.006, -0.002, 0, 14, 0, 0))), (80, st, EASE)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (19, {"tail": (8, -14, 16, -24, 12, -40)}), (42, {"tail": (12, 0, 20, 0, 16, 0)}), (60, {"tail": (8, 14, 16, 24, 12, 40)}), (90, {"tail": (-6, 6, 10, 10, 10, 20)})])
    c.tail_lag = 2.0
    c.poses([(0, ears((0, 0, 0))), (19, ears((8, 0, -4))), (36, ears((-8, 0, 4))), (60, ears((8, 0, 4))), (77, ears((-8, 0, 0)), FAST), (90, ears((0, 0, 0)))])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 2.8})
    c.poses([(0, face(smile=0.2, brow_up=0.1, cheek_puff=0.0, brow_angry=0.0, mouth_open=0.0, brow_down=0.0)), (19, face(brow_down=0.3, smile=0.0)), (30, face(cheek_puff=0.6, brow_angry=0.4, brow_down=0.0)), (42, face(cheek_puff=0.3)),
             (60, face(cheek_puff=0.0, brow_angry=0.0, brow_down=0.3, mouth_open=0.1)), (70, face(smile=0.4, brow_up=0.3, brow_down=0.0, mouth_open=0.0)), (80, face(smile=0.6, brow_up=0.4)), (90, face(smile=0.3, brow_up=0.1))])
    c.events += [(19, "grab", {}), (64, "contact", {"what": "bowl"}), (66, "release", {})]
    c.extras.update(colander=COL_C, bowl=BOWL_C, stickLen=STICK_LEN)
    return c



# =================================================================================
# ladle (plater on the range deck in front of the wok): the ladle up at eye height over the
# rim (arms high: the wok rim is at head height), the cup dips in at the far side, drags
# through the sauce toward the rat, then a slow, careful lift with the cup kept level (it is
# full: a sag and a counter-lean), out over the rim to the carry pose; a sniff of approval.
# ladle_pour: the cup over the bowl, a slow roll to pour, a drizzle loop, roll back, two
# drip-flicks, back to the carry pose.
# =================================================================================
LADLE_CARRY = ((-0.030, -0.022, 0.096), (9, 4, 0))
LADLE_CARRY_P = ((-0.032, -0.022, 0.104), (9, 6, 0))


def ladle_cup(pos, d):
    q = Vector(d)
    return q


def clip_ladle():
    N = 75
    c = Clip("ladle", N, loop=False)
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=-90), "L": dict(offset=(0, -0.016, -0.002), roll=-90)}
    c.tool_side, c.tool_name = "R", "ladle"
    gC, aC = LADLE_CARRY
    gIn = (-0.030, -0.030, 0.090)
    tool_ypr(
        c,
        [(0, gC, EASE), (10, (-0.030, -0.022, 0.098)), (18, add(gIn, (0, 0.004, 0.006))), (24, gIn, EASE), (34, add(gIn, (0.0, 0.020, 0.002)), EASE), (38, add(gIn, (0.0, 0.022, 0.004))),
         (50, (-0.030, -0.016, 0.104), EASE), (58, (-0.030, -0.020, 0.098)), (66, gC, EASE), (75, gC, EASE)],
        [(0, aC, EASE), (10, (9, 2, 0)), (18, (10, -10, 0)), (24, (10, -15, 0), EASE), (34, (10, -9, -4), EASE), (38, (10, -2, 0)), (50, (9, 4, 0), EASE), (58, (9, 5, 0)), (66, aC, EASE), (75, aC, EASE)],
    )
    c.poses([(0, {"elbow.L": (1, 0.2, -0.8), "elbow.R": (-1, 0.2, -0.8), "curl.L": (70, 75, 80, 85), "curl.R": (80, 84, 88, 90), "gripw.L": 0.0, "arm.L": WL((0.044, -0.006, 0.070)), "hand.L": (0, 30, -40)}),
             (24, {"arm.L": WL((0.050, -0.004, 0.080)), "curl.L": (20, 25, 30, 35)}, EASE), (38, {"elbow.L": (1, 0.6, -0.4), "elbow.R": (-1, 0.6, -0.4), "arm.L": WL((0.046, 0.0, 0.076))}), (66, {"elbow.L": (1, 0.2, -0.8), "elbow.R": (-1, 0.2, -0.8), "arm.L": WL((0.044, -0.006, 0.070)), "curl.L": (30, 35, 40, 45)}, EASE)])
    c.poses(
        [
            (0, body(hl=(0, 0.0, CROUCH), hips=(4, 0, 0), sp=(1, 0, 0), ch=(-2, 0, 0), nk=(-6, 0, 0), hd=(-10, 0, 0)), EASE),
            (10, body(hl=(0, -0.002, CROUCH + 0.004), hips=(6, 0, 0), sp=(2, 0, 0), ch=(0, 0, 0), nk=(-12, 0, 0), hd=(-18, 0, 0))),
            (24, body(hl=(0, -0.004, CROUCH + 0.005), hips=(12, 0, 2), sp=(4, 0, 1), ch=(3, 0, 1), nk=(-18, 0, 0), hd=(-22, 2, 2)), EASE),
            (34, body(hl=(0, 0.000, CROUCH + 0.003), hips=(8, 0, -2), ch=(0, 0, -2), hd=(-20, -2, -2)), EASE),
            (38, body(hl=(0, 0.002, CROUCH + 0.001), hips=(4, 0, 0), ch=(-3, 0, 0), hd=(-16, 0, 0))),
            (50, body(hl=(0, 0.006, CROUCH + 0.004), hips=(-2, 0, 0), sp=(-2, 0, 0), ch=(-7, 0, 0), nk=(-8, 0, 0), hd=(-14, 0, 0)), EASE),
            (58, body(hl=(0, 0.004, CROUCH + 0.002), hips=(0, 0, 0), ch=(-5, 0, 0), nk=(-4, 0, 0), hd=(-6, 4, 4))),
            (64, {"head": (-2, 4, 6), "neck": (-2, 0, 0)}, EASE),
            (75, body(hl=(0, 0.0, CROUCH), hips=(4, 0, 0), sp=(1, 0, 0), ch=(-2, 0, 0), nk=(-6, 0, 0), hd=(-10, 0, 0)), EASE),
        ]
    )
    c.lags.update({"head": 1.5, "chest": 0.8})
    st = lambda r: feet((0.005, 0.0, 0, 12, r, 0), (0.005, -0.002, 0, 12, r, 0))
    c.poses([(0, st(0)), (10, st(10)), (24, st(14), EASE), (38, st(8)), (50, st(2), EASE), (60, st(0), EASE)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (24, {"tail": (12, -6, 20, -10, 16, -20)}), (50, {"tail": (-8, 8, 6, 14, 4, 26)}), (75, {"tail": (-6, 6, 10, 10, 10, 20)})])
    c.tail_lag = 2
    c.poses([(0, ears((0, 0, 0))), (24, ears((10, 0, -2))), (50, ears((-6, 0, 2))), (66, ears((8, 0, -2))), (75, ears((0, 0, 0)))])
    w0 = {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}
    tw = lambda a: {"whiskers.L": (-a, 0, a * 0.6), "whiskers.R": (-a, 0, -a * 0.6), "nose": (-a * 0.8, 0, 0)}
    c.poses([(0, w0), (60, w0), (62, tw(12), FAST), (64, w0), (66, tw(12), FAST), (69, w0, EASE)])
    c.poses([(0, face(smile=0.2, brow_up=0.0, brow_down=0.0, mouth_open=0.0, sniff=0.0, cheek_puff=0.0, blink_L=0.0, blink_R=0.0)), (18, face(brow_down=0.4, mouth_open=0.1, smile=0.0)), (38, face(brow_down=0.5, cheek_puff=0.3)), (50, face(brow_down=0.2, cheek_puff=0.0, brow_up=0.2)),
             (62, face(sniff=0.9, brow_up=0.4, mouth_open=0.0), FAST), (64, face(sniff=0.2)), (66, face(sniff=0.9), FAST), (70, face(sniff=0.0, smile=0.7, blink_L=0.6, blink_R=0.6)), (75, face(smile=0.5, blink_L=0.0, blink_R=0.0))])
    c.events += [(24, "contact", {"what": "sauce"}), (36, "scoop", {}), (50, "lift", {})]
    c.extras.update(wok=dict(fwd=WOK_FWD, rim=WOK_RIM, step=LADLE_STEP), ladle=[LADLE_LEN, LADLE_DROP])
    return c


def clip_ladle_pour():
    N = 75
    c = Clip("ladle_pour", N, loop=False)
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=-90), "L": dict(offset=(0, -0.016, -0.002), roll=-90)}
    c.tool_side, c.tool_name = "R", "ladle"
    gC, aC = LADLE_CARRY_P
    gP = (-0.052, -0.030, 0.112)
    tool_ypr_cup(
        c,
        [(0, gC, EASE), (10, (-0.036, -0.025, 0.104), EASE), (16, (-0.044, -0.027, 0.104), EASE), (26, add(gP, (0.004, 0, -0.004))), (32, add(gP, (0.0, -0.004, -0.006))), (38, add(gP, (-0.004, 0.0, -0.004))), (44, add(gP, (0.0, 0.004, -0.004))), (50, gP),
         (56, (-0.044, -0.026, 0.104), EASE), (59, (-0.042, -0.025, 0.100), FAST), (62, (-0.040, -0.025, 0.104)), (65, (-0.038, -0.025, 0.100), FAST), (75, gC, EASE)],
        [(0, aC, EASE), (10, (9, 4, 0), EASE), (16, (9, 4, -8), EASE), (26, (9, 2, -66)), (32, (11, 0, -76)), (38, (9, 0, -72)), (44, (7, 0, -76)), (50, (9, 1, -70)), (56, (9, 4, 0), EASE), (59, (9, -2, 0), FAST), (62, (9, 4, 0)), (65, (9, -1, 0), FAST), (75, aC, EASE)],
        LADLE_LEN, LADLE_DROP,
    )
    c.poses([(0, {"elbow.L": (1, 0.2, -0.8), "elbow.R": (-1, 0.2, -0.8), "curl.L": (30, 35, 40, 45), "curl.R": (80, 84, 88, 90), "gripw.L": 0.0, "arm.L": WL((0.044, -0.006, 0.070)), "hand.L": (0, 30, -40)}),
             (26, {"arm.L": WL((0.052, -0.002, 0.084)), "hand.L": (0, 20, -20), "curl.L": (10, 15, 20, 25)}, EASE), (50, {"arm.L": WL((0.050, -0.002, 0.082))}), (66, {"arm.L": WL((0.044, -0.006, 0.070)), "hand.L": (0, 30, -40), "curl.L": (30, 35, 40, 45)}, EASE)])
    B0 = body(hl=(0, 0.0, CROUCH), hips=(4, 0, 0), sp=(1, 0, 0), ch=(-2, 0, 0), nk=(-6, 0, 0), hd=(-10, 0, 0))
    c.poses(
        [
            (0, B0, EASE),
            (16, body(hl=(0, -0.002, CROUCH + 0.002), hips=(8, 0, 0), sp=(3, 0, 0), ch=(2, 0, 0), nk=(-14, 0, 0), hd=(-20, 0, 0)), EASE),
            (26, body(hl=(0.002, -0.003, CROUCH + 0.002), hips=(10, 2, 4), ch=(3, 2, 4), nk=(-16, 0, 2), hd=(-24, 6, 6)), EASE),
            (38, {"head": (-24, 4, -2)}, EASE),
            (50, body(hl=(0.0, -0.002, CROUCH + 0.002), hips=(8, 0, 0), ch=(2, 0, 0), hd=(-22, 0, 0)), EASE),
            (60, {"head": (-16, 0, 0)}), (66, body(hd=(-12, 6, 8), ch=(-4, 0, 0)), EASE),
            (75, B0, EASE),
        ]
    )
    c.lags.update({"head": 1.5, "chest": 0.8})
    st = lambda r: feet((0.005, 0.0, 0, 12, r, 0), (0.005, -0.002, 0, 12, r, 0))
    c.poses([(0, st(0)), (16, st(6), EASE), (50, st(6), EASE), (66, st(0), EASE)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (26, {"tail": (8, 10, 16, 18, 12, 30)}), (50, {"tail": (8, -10, 16, -18, 12, -30)}), (75, {"tail": (-6, 6, 10, 10, 10, 20)})])
    c.tail_lag = 2.4
    c.poses([(0, ears((0, 0, 0))), (26, ears((10, 0, -2))), (59, ears((-6, 0, 2)), FAST), (66, ears((6, 0, 0))), (75, ears((0, 0, 0)))])
    c.poses([(0, face(smile=0.3, brow_up=0.0, brow_down=0.0, mouth_open=0.0, blink_L=0.0, blink_R=0.0)), (16, face(brow_down=0.4, mouth_open=0.12, smile=0.1)), (40, face(brow_down=0.5, mouth_open=0.15)), (52, face(brow_down=0.0, brow_up=0.5, smile=0.6, mouth_open=0.0)), (66, face(smile=0.8, blink_L=0.5, blink_R=0.5)), (75, face(smile=0.4, blink_L=0.0, blink_R=0.0, brow_up=0.1))])
    c.events += [(28, "contact", {"what": "pour"}), (28, "pour", {}), (59, "flick", {})]
    c.extras.update(bowl=dict(fwd=POUR_FWD, rim=BOWL_RIM), ladle=[LADLE_LEN, LADLE_DROP])
    return c


# =================================================================================
# sprinkle (scallion_cut): the little dish cradled in the left hand at the chest (tool frame
# side L, +Y = dish up). Right hand pinches greens, rises over the bowl, finger-rub sprinkle
# while the hand travels; again; then the flourish: the right hand sweeps up and out in a
# "voilà", chest proud, chin up, eyes shut in a grin, tail curling, a bounce on the toes.
# sprinkle_pinch: the same two pinches as a loop without the flourish (earlier bowls).
# =================================================================================
DISH_HOLD = (0.030, -0.040, 0.070)


def sprinkle_common(c, N, flourish):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    c.tool_side, c.tool_name = "L", "dish"
    D = Curve([(0, DISH_HOLD), (N * 0.25, add(DISH_HOLD, (-0.002, -0.004, 0.004)), EASE), (N * 0.5, DISH_HOLD, EASE), (N * 0.75, add(DISH_HOLD, (-0.002, -0.004, 0.004)), EASE)] if not flourish else
              [(0, DISH_HOLD), (14, add(DISH_HOLD, (-0.004, -0.006, 0.006)), EASE), (30, DISH_HOLD, EASE), (44, add(DISH_HOLD, (-0.004, -0.006, 0.006)), EASE), (60, DISH_HOLD, EASE), (70, add(DISH_HOLD, (0.004, 0.004, 0.010)), EASE), (90, add(DISH_HOLD, (0.004, 0.004, 0.010)), EASE), (108, DISH_HOLD, EASE)],
              N if not flourish else None)
    tilt = Curve([(0, 8.0)], None)
    c.fn("tool", lambda fr: aim(D(fr), (0.0, math.sin(math.radians(tilt(fr))), math.cos(math.radians(tilt(fr)))), 0.0, (0, -1, 0)))
    # left wrist under the dish (palm up): the dish base sits on the palm
    c.fn("arm.L", lambda fr: W_of("L", tuple(Vector(D(fr)) + Vector((0.010, 0.006, -0.010)))))
    c.poses([(0, {"hand.L": (-10, -10, -100), "curl.L": (40, 45, 50, 55), "elbow.L": (1, 0.6, -0.8)})])
    dish_in = add(DISH_HOLD, (-0.006, 0.0, 0.014))
    over = lambda dx: (dx, -SPR_FWD + 0.036, BOWL_RIM + 0.036)
    keys = [(0, dish_in, EASE), (6, add(dish_in, (0, 0, -0.004)), EASE), (12, add(dish_in, (0, 0, 0.012))), (20, over(-0.004)), (30, over(-0.022), "lin"), (36, add(over(-0.020), (0, 0.006, 0.008))), (44, add(dish_in, (0, 0, 0.004)), EASE), (48, add(dish_in, (0, 0, -0.004)), EASE), (54, add(dish_in, (0, 0, 0.012)))]
    if flourish:
        keys += [(62, over(-0.006)), (72, over(-0.024), "lin"), (76, add(over(-0.026), (0, 0.006, 0.006))), (82, (-0.034, -0.012, 0.080), FAST), (88, (-0.040, -0.012, 0.106)), (92, (-0.043, -0.010, 0.110), EASE), (100, (-0.042, -0.010, 0.108), EASE), (112, (-0.036, -0.028, 0.072), EASE)]
    keys = [(k[0], k[1], k[2] if len(k) > 2 else "auto") for k in keys]
    c.key("arm.R", [(f, WR(p), m) for f, p, m in keys])
    if not flourish:
        c.ch["arm.R"] = Curve([(f, WR(p), m) for f, p, m in keys[:-1]], N)
    pinch = (70, 30, 75, 85)
    open_ = (20, 25, 30, 35)
    rub = lambda f: [(f, {"curl.R": (55, 20, 70, 80)}, FAST), (f + 2, {"curl.R": (70, 35, 75, 85)}, FAST)]
    ck = [(0, {"curl.R": open_, "hand.R": ME((30, 40, -90)), "elbow.R": (-1, 0.5, -0.6)}), (5, {"curl.R": pinch}, FAST)]
    for f in (20, 24, 28):
        ck += rub(f)
    ck += [(34, {"curl.R": (40, 10, 50, 60)}), (44, {"curl.R": open_}), (49, {"curl.R": pinch}, FAST)]
    if flourish:
        for f in (64, 68, 72):
            ck += rub(f)
        ck += [(78, {"curl.R": (40, 10, 50, 60)}), (86, {"curl.R": (0, 0, 5, 10), "spread.R": 16, "hand.R": ME((-40, -30, 40))}, FAST), (100, {"curl.R": (5, 5, 10, 15), "spread.R": 12}), (112, {"curl.R": (30, 40, 45, 55), "spread.R": 0, "hand.R": ME((30, 40, -90))}, EASE)]
    c.poses(ck)
    B0 = body(hl=(0, 0.0, CROUCH), hips=(6, 0, 0), sp=(2, 0, 0), ch=(1, 0, 0), nk=(-10, 0, 0), hd=(-14, 0, 0))
    LOOK_BOWL = body(hl=(-0.002, -0.004, CROUCH - 0.002), hips=(18, -2, 8), sp=(6, -1, 4), ch=(5, -1, 5), nk=(-16, 0, -4), hd=(-26, -2, -10))
    LOOK_DISH = body(hl=(0.002, 0.0, CROUCH - 0.001), hips=(8, 2, 6), sp=(3, 1, 3), ch=(2, 1, 4), nk=(-14, 0, 4), hd=(-24, 4, 12))
    bk = [(0, LOOK_DISH, EASE), (12, LOOK_DISH), (20, LOOK_BOWL, EASE), (30, dict(LOOK_BOWL, **{"head": (-22, -2, -14)}), EASE), (40, B0), (48, LOOK_DISH, EASE)]
    if flourish:
        bk += [(56, LOOK_DISH), (64, LOOK_BOWL, EASE), (74, dict(LOOK_BOWL, **{"head": (-22, -2, -14)}), EASE),
               (80, body(hl=(0, 0.004, CROUCH - 0.006), hips=(10, 0, 0), sp=(4, 0, 0), ch=(4, 0, 0), nk=(-8, 0, 0), hd=(-10, 0, 0)), EASE),
               (88, body(hl=(0, -0.002, CROUCH + 0.006), hips=(-4, 2, -6), sp=(-4, 1, -3), ch=(-12, 2, -6), nk=(2, 0, -2), hd=(-6, 6, -12)), FAST),
               (92, body(hl=(0, -0.002, CROUCH + 0.007), ch=(-13, 2, -6), hd=(-8, 6, -12)), EASE),
               (102, body(hl=(0, -0.001, CROUCH + 0.005), ch=(-11, 2, -5), hd=(-6, 4, -10)), EASE),
               (112, B0, EASE)]
    else:
        bk[0] = (0, LOOK_DISH, EASE)
    c.poses(bk)
    c.lags.update({"head": 1.4, "chest": 0.7})
    st = lambda rl, rr: feet((0.005, 0.0, 0, 12, rl, 0), (0.005, -0.002, 0, 12, rr, 0))
    fk = [(0, st(0, 0)), (20, st(0, 6)), (40, st(0, 0), EASE)]
    if flourish:
        fk += [(64, st(0, 6)), (80, st(-2, -2), EASE), (88, st(18, 18), FAST), (94, st(14, 14)), (98, st(0, 0), HIT), (112, st(0, 0))]
    c.poses(fk)
    tk = [(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (24, {"tail": (-6, -8, 10, -12, 10, -20)})]
    if flourish:
        tk += [(48, {"tail": (-6, 6, 10, 10, 10, 20)}), (70, {"tail": (-6, -8, 10, -12, 10, -20)}), (88, {"tail": (-14, 20, 20, 50, 30, 120)}, FAST), (104, {"tail": (-10, 16, 18, 44, 26, 100)}), (118, {"tail": (-6, 6, 10, 10, 10, 20)})]
    c.poses(tk)
    c.tail_lag = 2.0
    ek = [(0, ears((4, 0, 0))), (24, ears((8, 0, -2), (2, 0, 2))), (44, ears((4, 0, 0)))]
    if flourish:
        ek += [(70, ears((8, 0, -2), (2, 0, 2))), (88, ears((-16, 0, 8)), FAST), (96, ears((10, 0, -4))), (112, ears((0, 0, 0)))]
    c.poses(ek)
    c.lags.update({"ear_01.L": 2, "ear_01.R": 2.6})
    fk_ = [(0, face(smile=0.3, brow_up=0.2, mouth_open=0.0, blink_L=0.0, blink_R=0.0, brow_down=0.0)), (20, face(brow_down=0.2, brow_up=0.0, mouth_open=0.1)), (34, face(smile=0.5, brow_up=0.3, brow_down=0.0, mouth_open=0.0))]
    if flourish:
        fk_ += [(64, face(brow_down=0.2, brow_up=0.0, mouth_open=0.1, smile=0.3)), (80, face(smile=0.5, brow_down=0.0)), (88, face(smile=1.0, brow_up=0.8, blink_L=0.9, blink_R=0.9, mouth_open=0.3), FAST), (102, face(smile=1.0, blink_L=0.85, blink_R=0.85, mouth_open=0.2)), (112, face(smile=0.6, brow_up=0.3, blink_L=0.0, blink_R=0.0, mouth_open=0.0))]
    c.poses(fk_)
    c.events += [(5, "pinch", {}), (22, "contact", {"what": "greens"})]
    if flourish:
        c.events += [(49, "pinch", {}), (66, "contact", {"what": "greens"}), (88, "flourish", {})]
        c.extras["noBlink"] = [[84 / L.FPS, 108 / L.FPS]]
    c.extras.update(bowl=dict(fwd=SPR_FWD, rim=BOWL_RIM), dish=DISH_HOLD)


def clip_sprinkle_pinch():
    N = 52
    c = Clip("sprinkle_pinch", N)
    sprinkle_common(c, N, False)
    return c


def clip_sprinkle():
    N = 118
    c = Clip("sprinkle", N, loop=False)
    sprinkle_common(c, N, True)
    # stretch the flourish (from f74) by 1.35x so the dip, the burst and the proud hold read
    T0, K = 74.0, 1.35
    remap = lambda fr: fr if fr < T0 else T0 + (fr - T0) / K
    for k, fn in list(c.ch.items()):
        c.ch[k] = (lambda fn: (lambda fr: fn(remap(fr))))(fn)
    for k, fn in list(c.face.items()):
        c.face[k] = (lambda fn: (lambda fr: fn(remap(fr))))(fn)
    c.events = [(f if f < T0 else T0 + (f - T0) * K, n, d) for f, n, d in c.events]
    c.extras["noBlink"] = [[(T0 + (84 - T0) * K) / L.FPS, (T0 + (108 - T0) * K) / L.FPS]]
    c.length = int(round(T0 + (N - T0) * K))
    return c


CLIPS_UPRIGHT_V1 = [clip_rinse, clip_slice, clip_slice_scrape, clip_drop_in, clip_noodle_stir, clip_tip_pot_a, clip_tip_pot_b, clip_portion, clip_ladle, clip_ladle_pour, clip_sprinkle_pinch, clip_sprinkle]


# ---------------------------------------------------------------------------------
# reach checker: blender -b --factory-startup -P tools/blender/anim_clips_noodles.py -- --check [names]
# ---------------------------------------------------------------------------------
# head volume measured from rat.glb (rest pose): cranium x±0.026 y-0.03..+0.025 z0.10..0.162, muzzle x±0.013 y-0.08..-0.03 z0.11..0.15
HEAD_SPHERES = [((0, -0.003, 0.128), 0.032), ((0, -0.003, 0.148), 0.026), ((0, -0.040, 0.130), 0.021), ((0, -0.062, 0.130), 0.016), ((0, -0.076, 0.128), 0.008)]
TOOL_SEG = {"chopsticks_long": (-0.12, 0.25), "ladle": (-0.04, 0.20), "knife": (-0.048, 0.086), "scallion": (0.0, 0.20), "dish": (-0.02, 0.03)}


def _check():
    import sys as _s
    import bpy

    argv = _s.argv[_s.argv.index("--") + 1:] if "--" in _s.argv else []
    only = set(argv[1].split(",")) if len(argv) > 1 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    here = os.path.dirname(os.path.abspath(__file__))
    bpy.ops.import_scene.gltf(filepath=os.path.join(here, "..", "..", "assets", "models", "rat.glb"), bone_heuristic="TEMPERANCE")
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    rest = L.Rest(arm)
    for fn in CLIPS:
        c = fn()
        if only and c.name not in only:
            continue
        worst = {}
        tips = []
        bad = {}
        clear = (1.0, -1)
        nfr = c.length + (0 if c.loop else 1)
        for fr in range(0, nfr):
            p = L.solve_frame(c, rest, fr)
            Dc, P = p.fk()
            for s in ("L", "R"):
                mode = c.arm_mode[s]
                if mode == "fk":
                    continue
                if mode == "grip" and p.tool is not None and 0.001 < c.get(f"gripw.{s}", fr, 1.0) < 0.999:
                    continue
                if mode == "grip" and c.get(f"gripw.{s}", fr, 1.0) <= 0.001:
                    mode = "ik"
                if mode == "grip" and p.tool is not None:
                    tp, tq = p.tool
                    gr = c.grips[s]
                    off = Vector(L._vec(c.get(f"grip.{s}", fr, gr.get("offset", (0, 0, 0)))))
                    want = tp + tq @ off
                    got = P[f"prop.{s}"] if f"prop.{s}" in P else P[f"hand.{s}"]
                    # prop bone head posed: hand head + Dhand @ (prop - hand rest)
                    got = P[f"hand.{s}"] + Dc[f"hand.{s}"] @ (rest.head(f"prop.{s}") - rest.head(f"hand.{s}"))
                else:
                    av = Vector(L._vec(c.get(f"arm.{s}", fr, (0, 0, 0))))
                    want = rest.head(f"hand.{s}") + av
                    if c.arm_space[s] == "chest":
                        want = p.point("chest", want)
                    got = P[f"hand.{s}"]
                e = (got - want).length
                if e > worst.get(s, (0, 0))[0]:
                    sh = P[f"upper_arm.{s}"]
                    worst[s] = (e, fr, tuple(round(x * 1000) for x in (want - sh)), round((want - sh).length * 1000))
                if "--v" in argv and e > 0.004:
                    bad.setdefault(s, []).append("%d:%.0f" % (fr, e * 1000))
            if p.tool is not None and c.tool_name in TOOL_SEG:
                tp, tq = p.tool
                dvec = tq @ Vector((0, -1, 0))
                b0, b1 = TOOL_SEG[c.tool_name]
                A, B = tp + dvec * b0, tp + dvec * b1
                for cen, rad in [(p.point("head", hp), hr) for hp, hr in HEAD_SPHERES]:
                    t_ = max(0.0, min(1.0, (cen - A).dot(B - A) / max((B - A).length_squared, 1e-9)))
                    dd = (A + (B - A) * t_ - cen).length - rad
                    if dd < clear[0]:
                        clear = (dd, fr)
            if p.tool is not None and fr % 6 == 0:
                tp, tq = p.tool
                tipv = tq @ Vector((0, -1, 0))
                tips.append((fr, tuple(round(x, 3) for x in tp), tuple(round(x, 2) for x in tipv)))
        print("CHECK %-15s head-clear %+.0fmm@%d " % (c.name, clear[0] * 1000, clear[1]) + "  ".join("%s err %.1fmm @%d need%s|%d|" % (s, w[0] * 1000, w[1], w[2], w[3]) for s, w in worst.items()))
        for s_, b in bad.items():
            print("   bad", s_, " ".join(b))
        if "--tips" in argv:
            for t in tips:
                print("   tool", t)


if __name__ == "__main__":
    _check()
