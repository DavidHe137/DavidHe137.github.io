"""Egg station clips (animation unit `eggs`; SPEC §18 step 2): crack, toss, whisk, pinch.

Rats: cracker_1, cracker_2 (crack + toss), whisker (whisk), seasoner (pinch: the salt into the
egg bowl). Recipe data: content/scene/animation/eggs.json. Notes: docs/agent-notes/animation-eggs.md.

Station geometry (root space, Blender armature axes: -Y forward, +X the rat's left, +Z up).
Every reach-sensitive or prop-sensitive number is a named constant below (§20/§21: the rat and
the props can change; re-tune here, rebuild, re-shoot). Prop sizes come from props.glb
(probed with tools/web/anim_probe.html, see the notes): the egg is a real large egg
(44 x 57 mm) and the mixing bowl a real bowl, so a 0.16 m rat HUGS the egg with both hands
and has to lean in to reach anything. That scale contrast is the charm, not a bug.

Held-object frames (the `tool` channel) assume the director maps food / containers UPRIGHT:
the object's +Y (its up) on the tool frame's +Z and its +Z on the tool's +Y (TOOL_AXES, the
same mapping tools use). At tool rotation (0,0,0) an egg stands blunt end up.

Grip offsets (clip.grips / grip.<side>) are in the tool ROTATION's armature axes (+X = the
rat's left, -Y = forward), not in the TOOL_F0 frame.

Egg life (object `egg_n`, type egg), driven by clip events (meta.eggParts documents the parts):
  whole   -'crack'-> cracked   the flank bonks the rim (crack, f CRACK_HIT)
  cracked -'split'-> shells    two parts: a = dyn_egg_shell_a (blunt top, flipped: opening
                               down) rides the R tool frame; b = dyn_egg_shell_b (pointed bottom,
                               still holding the yolk) stays rigid on prop.L from its pose at
                               'split' (the L hand leaves the grip at exactly that pose)
  'drop'                       yolk + white leave part b; the bowl gains one egg of raw level
  shells  -'nest'-> shells     the L hand re-caps the empty shell: part b is back in its egg
                               pose on the R tool frame (gripw.L returns to 1 at the same grip
                               offset), so from 'nest' on both parts ride the R tool frame
  'release' (toss)             the closed empty shell leaves both hands (a director `move`
                               flies it into the compost)
"""
from anim_common import *
import bpy

# ---------------------------------------------------------------------------------
# props (from props.glb @ origin/claude/kitchen-props 9206251; see the notes)
# ---------------------------------------------------------------------------------
EGG_RAD = 0.022        # equatorial radius (44 mm egg)
EGG_HALF = 0.0285      # half length (57 mm egg)
BOWL_R = 0.0705        # prop_egg_bowl rim radius
BOWL_RIM = 0.062       # rim height above its base (the counter)
BOWL_FILL = 0.035      # liquid surface at 4 eggs (props extras fill_height)
CHOP_TIP = 0.155       # dyn_chopsticks: origin (props' right-hand grip) -> socket_tip
SALT_R = 0.045         # prop_salt bowl radius
SALT_RIM = 0.044
SALT_TOP = 0.024       # salt mound top
# ---------------------------------------------------------------------------------
# rat (rat.glb v1: shoulders z 0.095, upper arm + forearm 0.038, belly front y -0.0235 at
# z 0.05-0.06 and -0.020 at z 0.075, muzzle to -0.076 at z 0.12). Root -> bowl centre per clip:
# ---------------------------------------------------------------------------------
CRACK_D = 0.130        # crack: the egg (hugged to the tummy) bonks the near rim
WHISK_D = 0.100        # whisk: tummy almost on the rim, left hand braces it
PINCH_D = 0.099        # pinch: the salt bowl sits at the rat's left (SALT_AT)
SALT_AT = (0.096, -0.030)  # pinch: salt-bowl centre in root space (x left, y fwd)
PALM = 0.004           # prop point (palm) clearance off a surface
RIM_NEAR = -(CRACK_D - BOWL_R)  # y of the near rim for the crack


# ---------------------------------------------------------------------------------
# shared bits
# ---------------------------------------------------------------------------------
def egg_grips(c, spread=EGG_RAD + PALM, z=0.0):
    """two palms on the egg's flanks."""
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = {"R": dict(offset=(-spread, 0, z), roll=-90), "L": dict(offset=(spread, 0, z), roll=90)}
    c.tool_side, c.tool_name = "R", "egg"


_REST = None


def rest():
    """rest data of the rig being baked (anim_build imports the rig before calling clip fns)"""
    global _REST
    if _REST is None:
        arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
        _REST = L.Rest(arms[0]) if arms else None
    return _REST


def grip_pose(c, side, fr):
    """(wrist offset for arm.<side> in root space, hand euler) reproducing the grip pose at fr
    exactly, so an arm can leave or rejoin a grip (gripw) without a pop."""
    R = rest()
    t = c.ch["tool"](fr)
    tp, tq = Vector(t[:3]), L.E(*t[3:6])
    gr = c.grips[side]
    off = Vector(c.ch[f"grip.{side}"](fr)) if f"grip.{side}" in c.ch else Vector(gr.get("offset", (0, 0, 0)))
    gq = tq @ L.Quaternion(Vector((0, 1, 0)), math.radians(gr.get("roll", 0)))
    gD = gq @ L.TOOL_F0 @ R.bones[f"prop.{side}"]["q"].inverted()
    prop_off = R.head(f"prop.{side}") - R.head(f"hand.{side}")
    wrist = tp + tq @ off - gD @ prop_off
    return wrist, gD


def q2e(q):
    e = q.to_euler("XYZ")
    return tuple(math.degrees(a) for a in e)


def ears(c, keys, lagL=1.5, lagR=2.4):
    """keys: (frame, (l_x, l_z), (r_x, r_z), mode)"""
    out = []
    for k in keys:
        f, l, r = k[0], k[1], k[2]
        m = k[3] if len(k) > 3 else "auto"
        out.append((f, {"ear_01.L": (l[0], 0, l[1]), "ear_01.R": (r[0], 0, r[1]), "ear_02.L": (l[0] * 0.7, 0, 0), "ear_02.R": (r[0] * 0.7, 0, 0)}, m))
    c.poses(out)
    c.lags.update({"ear_01.L": lagL, "ear_01.R": lagR, "ear_02.L": lagL + 1, "ear_02.R": lagR + 1})


def body(**kw):
    """pose dict from short names"""
    names = {"hl": "hips.loc", "hp": "hips", "s1": "spine_01", "s2": "spine_02", "ch": "chest", "nk": "neck", "hd": "head", "shL": "shoulder.L", "shR": "shoulder.R"}
    return {names.get(k, k): v for k, v in kw.items()}


# ---------------------------------------------------------------------------------
# crack (one-shot, 84 f): hug the big egg to the tummy -> heave it up and back (anticipation:
# weight to the heels, chest arched, head ducked aside to see past it) -> a whole-body bow that
# bonks the egg's flank on the near rim (HIT, 'crack') -> recoil wince -> lean out over the
# bowl, thumbs dig into the crack -> 'split': the right hand lifts the blunt top off like a lid,
# the left cradles the bottom half (yolk inside) and tips it -> 'drop' -> a beat watching the
# yolk slide in (moving hold, a little shake for the last drip) -> the left half comes back up
# under the lid ('nest': the empty shell is closed again) -> straighten up hugging the light,
# empty shell, pleased. Ends in the toss start pose.
# ---------------------------------------------------------------------------------
CRACK_N = 84
CRACK_HIT = 23
CRACK_SPLIT = 40
CRACK_DROP = 49
CRACK_NEST = 70
CRACK_END = (-0.004, -0.042, 0.076, -4, 0, 0)   # tool at the end (= toss start)


def _crack_contact():
    """egg centre when its front-lower flank (35 deg below the equator) sits on the near rim."""
    a = math.radians(35)
    return (-0.005, RIM_NEAR + EGG_RAD * math.cos(a) - 0.002, BOWL_RIM + EGG_RAD * math.sin(a) + 0.001)


def clip_crack():
    N = CRACK_N
    c = Clip("crack", N, loop=False)
    egg_grips(c)
    C = _crack_contact()
    S = (-0.004, C[1] - 0.003, C[2] + 0.003)  # egg centre at the split, over the rim
    c.poses(
        [
            (0, {"tool": (-0.004, -0.041, 0.074, 0, 0, 0)}, EASE),
            (6, {"tool": (-0.003, -0.042, 0.073, -3, 2, 4)}),
            (15, {"tool": (-0.004, -0.039, 0.082, -16, 4, 6)}),
            (19, {"tool": (-0.005, -0.038, 0.083, -19, 4, 7)}, EASE),
            (CRACK_HIT, {"tool": (C + (24, -2, 2), HIT)}),
            (26, {"tool": (C[0] + 0.001, C[1] + 0.003, C[2] + 0.004, 18, -1, 2)}),
            (29, {"tool": (C[0], C[1] + 0.001, C[2] + 0.0015, 22, 0, 1)}, EASE),
            (35, {"tool": (S[0] + 0.001, S[1], S[2] - 0.001, 30, 0, 0)}, EASE),
            (CRACK_SPLIT, {"tool": (S + (32, 0, -2))}, EASE),
            # the lid lifts up and out to the rat's right, tilting to look in
            (45, {"tool": (S[0] - 0.009, S[1] + 0.002, S[2] + 0.012, 14, -22, -8)}),
            (50, {"tool": (S[0] - 0.013, S[1] + 0.004, S[2] + 0.014, 8, -32, -12)}, EASE),
            (60, {"tool": (S[0] - 0.014, S[1] + 0.005, S[2] + 0.013, 6, -34, -12)}, EASE),
            # re-cap: the lid comes back over the bottom half
            (66, {"tool": (S[0] - 0.003, S[1] + 0.004, S[2] + 0.004, 10, -6, -2)}),
            (CRACK_NEST, {"tool": (S[0] - 0.001, S[1] + 0.004, S[2] + 0.002, 8, 0, 0)}, EASE),
            (78, {"tool": CRACK_END}),
            (84, {"tool": CRACK_END}, EASE),
        ]
    )
    # thumbs dig in: palms slide up the flanks toward the crack before the split
    g0 = EGG_RAD + PALM
    gk = []
    for f, z, sp, m in [(0, 0.0, g0, EASE), (29, 0.0, g0, EASE), (36, 0.006, g0 - 0.001, EASE), (CRACK_SPLIT, 0.007, g0 - 0.0015, EASE), (CRACK_NEST, 0.007, g0 - 0.0015, EASE), (80, 0.0, g0, EASE)]:
        gk.append((f, {"grip.R": (-sp, 0, z), "grip.L": (sp, 0, z)}, m))
    c.poses(gk)
    # left hand: grip until the split, then free IK carrying the bottom half (exact hand-off),
    # tipping it about the half's own centre to pour, then back into the grip to re-cap
    w0, q0 = grip_pose(c, "L", CRACK_SPLIT)
    cup = Vector(S) + L.E(32, 0, -2) @ Vector((0, 0, -0.012))  # bottom-half centre at the split
    hr = rest().head("hand.L")

    piv = cup + (w0 - cup) * 0.6  # tip about a point between the cup and the wrist

    def lk(fr, tip, dz=0.0, dy=0.0, yaw=0.0, mode="auto"):
        Rt = L.E(tip, 0, yaw)
        w = piv + Vector((0, dy, dz)) + Rt @ (w0 - piv)
        return (fr, {"arm.L": tuple(w - hr), "hand.L": q2e(Rt @ q0)}, mode)

    wn, qn = grip_pose(c, "L", CRACK_NEST)
    c.poses(
        [
            (0, {"gripw.L": 1.0}),
            lk(CRACK_SPLIT, 0, mode=EASE),
            lk(44, 20, dz=-0.001, dy=0.001),
            lk(CRACK_DROP, 62, dz=-0.002, dy=0.003),
            lk(53, 76, dz=-0.003, dy=0.003, mode=EASE),
            lk(55, 68, dz=-0.002, dy=0.0035, mode=FAST),
            lk(57, 78, dz=-0.0035, dy=0.003, mode=FAST),
            lk(60, 70, dz=-0.002, dy=0.0035, mode=EASE),
            lk(65, 10, dz=-0.001, dy=0.001),
            (CRACK_NEST, {"arm.L": tuple(wn - hr), "hand.L": q2e(qn)}, EASE),
        ]
    )
    c.key("gripw.L", [(0, 1.0, "step"), (CRACK_SPLIT, 0.0, "step"), (CRACK_NEST, 1.0, "step"), (N, 1.0, "step")])
    c.poses([(0, {"elbow.L": (1.0, 0.5, -0.6), "elbow.R": (-1.0, 0.5, -0.6)}), (15, {"elbow.L": (1.0, 0.2, -0.5), "elbow.R": (-1.0, 0.6, -0.2)}), (CRACK_HIT, {"elbow.L": (1.0, 0.6, -0.5), "elbow.R": (-1.0, 0.6, -0.5)}), (50, {"elbow.L": (1.0, 0.4, -0.8), "elbow.R": (-1.0, 0.2, -0.8)}), (78, {"elbow.L": (1.0, 0.5, -0.7), "elbow.R": (-1.0, 0.5, -0.7)})])
    # fingers: cupped round the egg; thumbs (finger_1) press at the dig; L cradles the cup
    hugc = (55, 60, 65, 70)
    c.poses(
        [
            (0, {"curl.L": hugc, "curl.R": hugc, "spread.L": 6, "spread.R": 6}),
            (19, {"curl.L": (62, 66, 70, 75), "curl.R": (62, 66, 70, 75)}, EASE),
            (CRACK_HIT, {"curl.L": (70, 72, 76, 80), "curl.R": (70, 72, 76, 80)}, FAST),
            (30, {"curl.L": hugc, "curl.R": hugc}),
            (36, {"curl.L": (20, 70, 74, 78), "curl.R": (20, 70, 74, 78), "spread.L": 12, "spread.R": 12}),
            (CRACK_SPLIT, {"curl.L": (30, 62, 66, 72), "curl.R": (25, 70, 74, 78)}, EASE),
            (46, {"curl.L": (50, 58, 62, 66), "curl.R": (50, 62, 66, 70), "spread.L": 4, "spread.R": 6}),
            (CRACK_NEST, {"curl.L": (40, 58, 62, 66), "curl.R": (40, 62, 66, 70)}),
            (80, {"curl.L": (45, 50, 55, 60), "curl.R": (45, 50, 55, 60), "spread.L": 4, "spread.R": 4}),
        ]
    )
    # body: settle -> heave back -> the bow (pelvis back as a counterweight, chest and head drive
    # down) -> recoil -> lean out over the bowl -> watch -> re-cap -> straighten up
    # the head is big and the muzzle long: the trunk barely bows (the knees and arms do the work),
    # the head stays pitched back and turned left so the egg works beside the muzzle, in view
    lean = body(hl=(0.0, 0.004, CROUCH - 0.005), hp=(9, 0, 0), s1=(3, 0, 0), s2=(2, 0, 0), ch=(2, 0, 0), nk=(-10, 0, 6), hd=(-14, 4, 16), shL=(0, 0, -22), shR=(0, 0, 22))
    c.poses(
        [
            (0, body(hl=(0, 0.002, CROUCH), hp=(4, 0, 0), s1=(2, 0, 0), s2=(2, 0, 0), ch=(1, 0, 0), nk=(-8, 0, 4), hd=(-12, 3, 12), shL=(0, 0, -16), shR=(0, 0, 16)), EASE),
            (6, body(hl=(0.0005, 0.002, CROUCH - 0.001), hp=(5, 0, -1), ch=(2, 0, -1), hd=(-10, 4, 14))),
            (15, body(hl=(0.001, 0.0, CROUCH + 0.005), hp=(2, 2, 3), s1=(0, 1, 1), s2=(-1, 1, 1), ch=(-3, 2, 3), nk=(-8, 4, 10), hd=(-20, 8, 24), shL=(0, 0, -18), shR=(0, 0, 22))),
            (19, body(hl=(0.0012, 0.0, CROUCH + 0.006), hp=(1, 2, 3), s1=(-1, 1, 1), s2=(-2, 1, 1), ch=(-4, 2, 3), nk=(-8, 4, 11), hd=(-22, 8, 26)), EASE),
            (CRACK_HIT, body(hl=(-0.0005, 0.004, CROUCH - 0.008), hp=(11, -1, 1), s1=(4, 0, 1), s2=(3, 0, 1), ch=(3, 0, 1), nk=(-10, 0, 6), hd=(-16, 3, 14), shL=(0, 0, -22), shR=(0, 0, 22)), HIT),
            (26, body(hl=(-0.0004, 0.0035, CROUCH - 0.0065), hp=(9, -1, 1), s1=(3, 0, 1), ch=(2, 0, 1), nk=(-12, 0, 6), hd=(-24, 5, 16))),
            (30, body(hl=(-0.0003, 0.0035, CROUCH - 0.006), hp=(9, 0, 1), s1=(3, 0, 1), ch=(2, 0, 1), nk=(-10, 0, 5), hd=(-18, 4, 14)), EASE),
            (36, lean, EASE),
            (CRACK_SPLIT, body(hl=(0.0, 0.0042, CROUCH - 0.0055), hp=(10, 0, 0)), EASE),
            (45, body(hl=(-0.0008, 0.004, CROUCH - 0.005), hp=(9, 1, -2), s1=(3, 0, -1), s2=(2, 0, -1), ch=(2, 1, -2), nk=(-10, 0, 6), hd=(-8, -2, 18))),
            (CRACK_DROP, body(hl=(-0.0004, 0.0045, CROUCH - 0.0055), hp=(10, 1, -1), ch=(3, 1, -1), nk=(-8, 0, 7), hd=(-4, -4, 20))),
            (55, body(hd=(-2, -7, 22), nk=(-7, 0, 7)), EASE),
            (61, body(hl=(-0.0004, 0.004, CROUCH - 0.005), hp=(9, 1, -1), ch=(2, 1, -1), hd=(-4, -6, 20)), EASE),
            (CRACK_NEST, body(hl=(0.0, 0.004, CROUCH - 0.005), hp=(8, 0, 0), ch=(2, 0, 0), nk=(-10, 0, 5), hd=(-14, 2, 14)), EASE),
            (77, body(hl=(0.0, 0.002, CROUCH + 0.001), hp=(3, 0, 0), s1=(2, 0, 0), s2=(1, 0, 0), ch=(-2, 0, 0), nk=(-6, 0, 2), hd=(-16, 4, 8), shL=(0, 0, -14), shR=(0, 0, 14))),
            (84, body(hl=(0.0, 0.002, CROUCH), hp=(4, 0, 0), s1=(2, 0, 0), s2=(2, 0, 0), ch=(1, 0, 0), nk=(-8, 0, 4), hd=(-12, 3, 10), shL=(0, 0, -16), shR=(0, 0, 16)), EASE),
        ]
    )
    c.lags.update({"head": 1.2, "neck": 0.6, "chest": 0.3})
    # feet: braced, a touch wide; toes lift as the weight rocks back on the heave, heels rise in the bow
    fl = lambda rl, rr: {"foot.L": (0.004, 0.0, 0, 12, rl, -rl * 0.4), "foot.R": MF((0.004, -0.006, 0, 14, rr, -rr * 0.4))}
    c.poses([(0, fl(0, 0)), (10, fl(0, 0), EASE), (17, fl(12, 10)), (20, fl(14, 12), EASE), (CRACK_HIT, fl(8, 12), FAST), (27, fl(3, 5)), (32, fl(6, 9), EASE), (68, fl(7, 10), EASE), (76, fl(0, 0), FAST)])
    c.poses([(0, {"knee.L": (0.3, -1, 0.2), "knee.R": (-0.3, -1, 0.2)})])
    # tail: lifts as a counterweight in the heave, whips at the hit, a lazy S while watching
    c.poses([(0, {"tail": (-4, 4, 10, 8, 10, 16)}), (15, {"tail": (-14, 10, 6, 14, 4, 20)}), (CRACK_HIT, {"tail": (22, -8, 28, -14, 26, -30)}, FAST), (30, {"tail": (10, 4, 16, 8, 12, 14)}), (CRACK_DROP, {"tail": (14, -6, 18, -12, 14, -22)}), (62, {"tail": (8, 8, 14, 14, 10, 24)}), (77, {"tail": (-8, -4, 8, -6, 8, -10)}), (84, {"tail": (-4, 4, 10, 8, 10, 16)}, EASE)])
    c.tail_lag = 1.6
    ears(c, [(0, (2, 0), (2, 0)), (15, (-10, 6), (-6, -4)), (CRACK_HIT, (-4, 0), (-2, 0)), (25, (22, -6), (18, 6), FAST), (31, (2, 0), (2, 0)), (CRACK_SPLIT, (10, -2), (12, 2)), (CRACK_DROP, (16, -4), (18, 4)), (62, (6, -2), (8, 2)), (CRACK_NEST, (-4, 2), (-2, -2)), (84, (2, 0), (2, 0), EASE)])
    c.poses([(0, {"jaw": (0, 0, 0)}), (CRACK_HIT - 1, {"jaw": (0, 0, 0)}), (CRACK_HIT + 1, {"jaw": (6, 0, 0)}, FAST), (28, {"jaw": (1, 0, 0)}), (51, {"jaw": (4, 0, 0)}), (62, {"jaw": (0, 0, 0)})])
    c.poses(
        [
            (0, {"face.smile": 0.25, "face.brow_up": 0.15, "face.brow_angry": 0.0, "face.mouth_open": 0.0, "face.cheek_puff": 0.0, "face.blink_L": 0.0, "face.blink_R": 0.0}),
            (12, {"face.smile": 0.0, "face.brow_angry": 0.55, "face.brow_up": 0.0, "face.cheek_puff": 0.5}),
            (19, {"face.brow_angry": 0.75, "face.cheek_puff": 0.8, "face.blink_L": 0.15, "face.blink_R": 0.15}),
            (CRACK_HIT, {"face.cheek_puff": 0.1, "face.mouth_open": 0.35, "face.blink_L": 0.75, "face.blink_R": 0.6}, FAST),
            (27, {"face.blink_L": 0.3, "face.blink_R": 0.2, "face.mouth_open": 0.15, "face.brow_angry": 0.3}),
            (31, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.brow_up": 0.4, "face.brow_angry": 0.0, "face.mouth_open": 0.0}),
            (37, {"face.brow_angry": 0.45, "face.brow_up": 0.0, "face.cheek_puff": 0.4, "face.smile": 0.0}),
            (CRACK_SPLIT, {"face.cheek_puff": 0.0, "face.brow_angry": 0.0, "face.brow_up": 0.6, "face.mouth_open": 0.25}, FAST),
            (CRACK_DROP, {"face.brow_up": 0.85, "face.mouth_open": 0.45, "face.smile": 0.2}),
            (55, {"face.mouth_open": 0.3, "face.smile": 0.55}),
            (62, {"face.smile": 0.85, "face.brow_up": 0.5, "face.mouth_open": 0.1, "face.blink_L": 0.0, "face.blink_R": 0.0}),
            (CRACK_NEST, {"face.smile": 0.6, "face.brow_up": 0.2}),
            (76, {"face.blink_L": 0.0, "face.blink_R": 0.0}),
            (78, {"face.blink_L": 0.75, "face.blink_R": 0.75, "face.smile": 0.9}, FAST),
            (81, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.75, "face.brow_up": 0.3}),
        ]
    )
    c.events += [(CRACK_HIT, "crack", {"hand": "R"}), (CRACK_SPLIT, "split", {"part": "b", "to": "L"}), (CRACK_DROP, "drop", {"into": "bowl"}), (CRACK_NEST, "nest", {"part": "b", "to": "R"})]
    c.extras["noBlink"] = [[CRACK_SPLIT / L.FPS, 62 / L.FPS]]
    c.extras["bowl"] = dict(center=(0.0, -CRACK_D), radius=BOWL_R, rim=BOWL_RIM, fill=BOWL_FILL)
    c.extras["eggParts"] = dict(a=dict(node="dyn_egg_shell_a", side="R", flip=True), b=dict(node="dyn_egg_shell_b", split="L rigid from 'split'", nest="R tool frame from 'nest'"))
    return c


# ---------------------------------------------------------------------------------
# toss (one-shot, 44 f): from the crack end pose (the closed empty shell hugged) the rat faces
# the compost (the director turns it), sinks and swings the shell down between the knees
# (anticipation), then a two-handed underhand "granny" flick up and out: 'release' at TOSS_REL,
# arms follow through high, up on the toes; a pleased bounce; dust the hands, arms down.
# ---------------------------------------------------------------------------------
TOSS_REL = 19


def clip_toss():
    N = 44
    c = Clip("toss", N, loop=False)
    egg_grips(c)
    g0 = EGG_RAD + PALM
    c.poses([(0, {"grip.R": (-g0, 0, 0), "grip.L": (g0, 0, 0)}), (TOSS_REL, {"grip.R": (-g0, 0, 0), "grip.L": (g0, 0, 0)}), (TOSS_REL + 3, {"grip.R": (-g0 - 0.006, 0, 0), "grip.L": (g0 + 0.006, 0, 0)}, FAST)])
    # the shell rides the tool frame until release; after it the tool frame just keeps tracking
    # the opening hands (the director flies the object from its release pose)
    c.poses(
        [
            (0, {"tool": CRACK_END}, EASE),
            (9, {"tool": (-0.004, -0.034, 0.050, -24, 0, 0)}),
            (13, {"tool": (-0.004, -0.033, 0.046, -30, 0, 0)}, EASE),
            (TOSS_REL, {"tool": (0.0, -0.050, 0.076, 40, 0, 0)}, FAST),
            (23, {"tool": (0.0, -0.044, 0.088, 55, 0, 0)}),
            (30, {"tool": (0.0, -0.040, 0.092, 45, 0, 0)}, EASE),
        ]
    )
    c.key("gripw.L", [(0, 1.0, EASE), (26, 1.0, EASE), (34, 0.0, EASE)])
    c.key("gripw.R", [(0, 1.0, EASE), (26, 1.0, EASE), (34, 0.0, EASE)])
    rest_L = add(W_of("L", (0.0545, 0.002, 0.095)), ARM_HANG)
    c.poses([(26, {"arm.L": W_of("L", (0.026, -0.030, 0.114)), "arm.R": W_of("R", (-0.026, -0.030, 0.114)), "hand.L": (40, 0, 80), "hand.R": ME((40, 0, 80))}), (36, {"arm.L": W_of("L", (0.030, -0.030, 0.074)), "arm.R": W_of("R", (-0.030, -0.030, 0.074)), "hand.L": (0, 40, 30), "hand.R": ME((0, 40, 30))}, EASE), (44, {"arm.L": rest_L, "arm.R": MX(rest_L), "hand.L": HAND_HANG, "hand.R": ME(HAND_HANG)}, EASE)])
    c.poses([(0, {"elbow.L": (1.0, 0.5, -0.7), "elbow.R": (-1.0, 0.5, -0.7)}), (13, {"elbow.L": (0.8, 1.0, -0.2), "elbow.R": (-0.8, 1.0, -0.2)}), (TOSS_REL, {"elbow.L": (1.0, 0.0, -0.6), "elbow.R": (-1.0, 0.0, -0.6)}), (44, {"elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)})])
    c.poses(
        [
            (0, {"curl.L": (45, 50, 55, 60), "curl.R": (45, 50, 55, 60)}),
            (TOSS_REL - 1, {"curl.L": (50, 56, 60, 64), "curl.R": (55, 62, 66, 70)}),
            (TOSS_REL + 2, {"curl.L": (5, 8, 10, 12), "curl.R": (5, 8, 10, 12), "spread.L": 16, "spread.R": 16}, FAST),
            (30, {"curl.L": (15, 20, 25, 30), "curl.R": (15, 20, 25, 30), "spread.L": 8, "spread.R": 8}),
            (36, {"curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45)}),
            (38, {"curl.L": (10, 15, 18, 22), "curl.R": (10, 15, 18, 22)}, FAST),
            (44, {"curl.L": (30, 40, 45, 50), "curl.R": (30, 40, 45, 50), "spread.L": 0, "spread.R": 0}),
        ]
    )
    c.poses(
        [
            (0, body(hl=(0.0, 0.002, CROUCH), hp=(4, 0, 0), s1=(3, 0, 0), s2=(2, 0, 0), ch=(0, 0, 0), nk=(-5, 0, 0), hd=(-6, 2, -2), shL=(0, 0, -12), shR=(0, 0, 12)), EASE),
            (9, body(hl=(0.0, 0.006, CROUCH - 0.013), hp=(10, 0, 0), s1=(3, 0, 0), s2=(2, 0, 0), ch=(2, 0, 0), nk=(-14, 0, 6), hd=(-22, 4, 14))),
            (13, body(hl=(0.0, 0.007, CROUCH - 0.015), hp=(11, 0, 0), s1=(3, 0, 0), ch=(2, 0, 0), nk=(-15, 0, 6), hd=(-24, 4, 15)), EASE),
            (TOSS_REL, body(hl=(0.0, 0.001, CROUCH + 0.005), hp=(8, 0, 0), s1=(2, 0, 0), s2=(1, 0, 0), ch=(0, 0, 0), nk=(-8, 0, 0), hd=(-16, 0, 0), shL=(0, 0, -20), shR=(0, 0, 20)), FAST),
            (24, body(hl=(0.0, -0.001, CROUCH + 0.008), hp=(3, 0, 0), s1=(0, 0, 0), s2=(-1, 0, 0), ch=(-3, 0, 0), hd=(-20, 2, 0), shL=(0, 0, -16), shR=(0, 0, 16))),
            (30, body(hl=(0.0, 0.001, CROUCH - 0.003), hp=(4, 0, 0), ch=(-2, 0, 0), hd=(-10, 3, 4)), EASE),
            (34, body(hl=(0.0, 0.0015, CROUCH + 0.001), hd=(-6, 2, 2), shL=(0, 0, -4), shR=(0, 0, 4))),
            (44, body(hl=(0.0, 0.0, CROUCH), hp=(3, 0, 0), s1=(2, 0, 0), s2=(1, 0, 0), ch=(0, 0, 0), nk=(-4, 0, 0), hd=(-4, 0, 0), shL=(0, 0, 0), shR=(0, 0, 0)), EASE),
        ]
    )
    c.lags.update({"head": 1.5, "neck": 0.8})
    fl = lambda r: {"foot.L": (0.004, 0.0, 0, 12, r, -r * 0.5), "foot.R": MF((0.004, -0.006, 0, 14, r, -r * 0.5))}
    c.poses([(0, fl(0)), (13, fl(0), EASE), (TOSS_REL, fl(16), FAST), (25, fl(18), EASE), (29, fl(0), FAST), (33, fl(4)), (37, fl(0), EASE)])
    c.poses([(0, {"knee.L": (0.3, -1, 0.2), "knee.R": (-0.3, -1, 0.2)})])
    c.poses([(0, {"tail": (-4, 4, 10, 8, 10, 16)}), (13, {"tail": (18, 0, 22, 6, 16, 10)}), (TOSS_REL, {"tail": (-16, 4, 0, 10, -6, 16)}, FAST), (30, {"tail": (6, -6, 14, -10, 12, -14)}), (44, {"tail": (-4, 4, 10, 8, 10, 16)}, EASE)])
    c.tail_lag = 1.8
    ears(c, [(0, (2, 0), (2, 0)), (13, (-12, 4), (-10, -4)), (TOSS_REL, (-4, 0), (-4, 0), FAST), (24, (18, -4), (16, 4)), (32, (-4, 2), (-2, -2)), (44, (0, 0), (0, 0), EASE)])
    c.poses(
        [
            (0, {"face.smile": 0.75, "face.brow_up": 0.3, "face.mouth_open": 0.0, "face.brow_angry": 0.0, "face.blink_L": 0.0, "face.blink_R": 0.0}),
            (11, {"face.smile": 0.3, "face.brow_angry": 0.4, "face.brow_up": 0.0, "face.blink_L": 0.2, "face.blink_R": 0.25}),
            (TOSS_REL, {"face.brow_angry": 0.0, "face.brow_up": 0.7, "face.mouth_open": 0.35, "face.smile": 0.5, "face.blink_L": 0.0, "face.blink_R": 0.0}, FAST),
            (28, {"face.mouth_open": 0.1, "face.smile": 0.95, "face.brow_up": 0.5}),
            (31, {"face.blink_L": 0.85, "face.blink_R": 0.85}, FAST),
            (34, {"face.blink_L": 0.0, "face.blink_R": 0.0}),
            (44, {"face.smile": 0.5, "face.brow_up": 0.15}),
        ]
    )
    c.events += [(TOSS_REL, "release", {"hands": "LR"})]
    c.extras["noBlink"] = [[0, 30 / L.FPS]]
    return c

# ---------------------------------------------------------------------------------
# whisk (loop, 52 f): tummy at the rim, left hand braced flat on it (fixed contact), chopsticks
# in the right hand, tips beating fast through the egg. Four quick strokes, each a slightly
# different size (never mechanical), then a big heavy accent stroke that lifts the tips and
# drives through with a grunt, then a recovery stroke. The shoulder leads, the chest counter-
# rotates, the pelvis braces back, the tail counterbalances opposite the hand.
# ---------------------------------------------------------------------------------
WHISK_N = 52
WHISK_BEATS = [(0, 7, 0.024, 0.014), (7, 13, 0.020, 0.012), (13, 20, 0.025, 0.015), (20, 26, 0.019, 0.011), (26, 40, 0.030, 0.018), (40, 52, 0.022, 0.013)]
WHISK_TIP_C = (0.010, -(WHISK_D - 0.014), BOWL_FILL - 0.012)  # tip circle centre (in the egg)
WHISK_AIM = (-0.032, -0.030, 0.090)  # the right hand's mean grip point (the sticks' pivot)
# where along the pair the rat holds it (from the props' grip toward the tips), derived so the
# tips reach WHISK_TIP_C from WHISK_AIM
CHOP_SLIDE = CHOP_TIP - (Vector(WHISK_TIP_C) - Vector(WHISK_AIM)).length
RIM_BRACE_L = (0.030, -(WHISK_D - math.sqrt(BOWL_R ** 2 - 0.030 ** 2)) + 0.004, BOWL_RIM + 0.006)


def _whisk_phase(f):
    """-> (beat index, phase 0..1) for frame f"""
    f = f % WHISK_N
    for i, (a, b, rx, ry) in enumerate(WHISK_BEATS):
        if a <= f < b:
            return i, (f - a) / (b - a)
    return len(WHISK_BEATS) - 1, 1.0


def _whisk_tip(f):
    i, u = _whisk_phase(f)
    a, b, rx, ry = WHISK_BEATS[i]
    # eased angular speed inside a stroke: fast through the far side (the drive), slower at the
    # near turn; beats blend their radii at the boundaries so the path stays continuous
    ang = 2 * math.pi * (u - 0.12 * math.sin(2 * math.pi * u))
    nxt = WHISK_BEATS[(i + 1) % len(WHISK_BEATS)]
    k = 0.5 - 0.5 * math.cos(math.pi * u)
    rx = rx + (nxt[2] - rx) * k * 0.5
    ry = ry + (nxt[3] - ry) * k * 0.5
    x = WHISK_TIP_C[0] + rx * math.cos(ang)
    y = WHISK_TIP_C[1] - ry * math.sin(ang)
    z = WHISK_TIP_C[2] + 0.003 * math.sin(ang)
    if i == 4:  # the accent: the tips lift near the surface on the wind-up, then plunge
        z += 0.010 * max(0.0, math.sin(math.pi * min(1, u * 1.6))) - 0.004 * max(0.0, math.sin(math.pi * u))
    return Vector((x, y, z))


def _whisk_effort(f):
    """0..1 drive per frame (peaks on the drive of each stroke, big on the accent)"""
    i, u = _whisk_phase(f)
    s = max(0.0, math.sin(2 * math.pi * u - 0.6))
    return s * (1.0 if i == 4 else 0.45)


def clip_whisk():
    N = WHISK_N
    c = Clip("whisk", N)
    c.arm_mode = {"L": "ik", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = {"R": dict(offset=(0, -CHOP_SLIDE, 0), roll=-90)}
    c.tool_side, c.tool_name = "R", "chopsticks"
    aim = Vector(WHISK_AIM)

    def tool(fr):
        T = _whisk_tip(fr)
        e = _whisk_effort(fr - 1.5)
        i, u = _whisk_phase(fr)
        # the hand end orbits opposite the tips (a lever about the fingers), led by the shoulder
        A = aim + Vector((0.004 * math.cos(2 * math.pi * u + 3.0), -0.006 * math.sin(2 * math.pi * u + 3.0), -0.005 * e))
        d = (T - A).normalized()
        return tool_from_dir(T - d * CHOP_TIP, d, (0, 1, 0.3))

    c.fn("tool", tool)
    c.poses([(0, {"arm.L": W_of("L", RIM_BRACE_L), "hand.L": (30, -10, 80), "curl.L": (10, 15, 20, 25), "spread.L": 10, "elbow.L": (1, 0.6, -0.2), "elbow.R": (-1, 0.2, -0.7), "curl.R": (40, 70, 78, 84), "spread.R": 4})])

    # body: braced lean; chest twist follows the hand's lateral swing (with lag); effort bobs
    def bodyf(name, base, amp_tw, amp_fx, lag):
        def f(fr):
            fr = fr - lag
            T = _whisk_tip(fr)
            e = _whisk_effort(fr)
            lat = (T.x - WHISK_TIP_C[0]) / 0.03
            fwd = -(T.y - WHISK_TIP_C[1]) / 0.016
            return (base[0] + amp_fx * (0.6 * e + 0.25 * fwd), base[1] - 0.3 * amp_tw * lat, base[2] - amp_tw * lat)
        c.fn(name, f)

    bodyf("hips", (18, 0, 2), 1.5, 1.5, 0)
    bodyf("spine_01", (7, 0, 1), 2.0, 1.5, 0.5)
    bodyf("spine_02", (6, 0, 1), 2.5, 1.5, 1.0)
    bodyf("chest", (6, 0, 0), 4.0, 2.0, 1.5)
    bodyf("neck", (-12, 0, 2), -1.5, -1.0, 2.5)
    bodyf("head", (-12, 2, 6), -2.0, -2.5, 3.5)
    c.fn("shoulder.R", lambda fr: (0, 0, 14 + 6 * _whisk_effort(fr)))
    c.poses([(0, {"shoulder.L": (0, 0, -16)})])

    def hipsloc(fr):
        e = _whisk_effort(fr - 1)
        T = _whisk_tip(fr - 1)
        return (-0.0012 * (T.x - WHISK_TIP_C[0]) / 0.02, 0.008 + 0.0012 * e, CROUCH - 0.006 - 0.0016 * e)

    c.fn("hips.loc", hipsloc)
    # feet: wide braced stance, the right heel lifts a hair on the accent drive
    def foot(side):
        def f(fr):
            i, u = _whisk_phase(fr - 1)
            acc = max(0.0, math.sin(math.pi * u)) if i == 4 else 0.0
            if side == "L":
                return (0.005, -0.002, 0, 14, 2.0 * acc, 0)
            return MF((0.006, 0.008, 0, 18, 9.0 * acc, -4 * acc))
        return f

    c.fn("foot.L", foot("L"))
    c.fn("foot.R", foot("R"))
    c.poses([(0, {"knee.L": (0.4, -1, 0.2), "knee.R": (-0.4, -1, 0.2)})])

    # tail counterbalances opposite the hand's lateral swing (sampled a few frames late)
    def tail(fr):
        T = _whisk_tip(fr - 3)
        lat = (T.x - WHISK_TIP_C[0]) / 0.03
        e = _whisk_effort(fr - 3)
        return (-10 + 6 * e, 8 * lat, 14, 14 * lat, 12, 26 * lat)

    c.fn("tail", tail)
    c.tail_lag = 1.5

    def ear(side):
        def f(fr):
            e = _whisk_effort(fr - (3 if side == "L" else 4))
            return (-6 - 10 * e, 0, (4 if side == "L" else -4) * (1 + e))
        return f

    c.fn("ear_01.L", ear("L"))
    c.fn("ear_01.R", ear("R"))
    c.fn("jaw", lambda fr: (5 * max(0.0, _whisk_effort(fr - 1) - 0.5) * 2, 0, 0))
    # face: concentrated effort; the accent is a puffed-cheek grunt with a squint, then relief
    c.poses(
        [
            (0, {"face.brow_angry": 0.45, "face.cheek_puff": 0.25, "face.smile": 0.1, "face.mouth_open": 0.0, "face.blink_L": 0.1, "face.blink_R": 0.1, "face.brow_up": 0.0}),
            (13, {"face.brow_angry": 0.5, "face.cheek_puff": 0.35}),
            (20, {"face.brow_angry": 0.4, "face.cheek_puff": 0.2}),
            (27, {"face.brow_angry": 0.75, "face.cheek_puff": 0.85, "face.blink_L": 0.45, "face.blink_R": 0.5, "face.smile": 0.0}),
            (34, {"face.brow_angry": 0.85, "face.cheek_puff": 0.1, "face.mouth_open": 0.45, "face.blink_L": 0.6, "face.blink_R": 0.65}, FAST),
            (40, {"face.brow_angry": 0.2, "face.mouth_open": 0.1, "face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.35, "face.brow_up": 0.3}),
            (46, {"face.brow_angry": 0.35, "face.smile": 0.2, "face.brow_up": 0.05, "face.cheek_puff": 0.2, "face.blink_L": 0.1, "face.blink_R": 0.1}),
        ]
    )
    c.events += [(30, "contact", {"bone": "prop.R"})]
    c.extras["noBlink"] = [[24 / L.FPS, 40 / L.FPS]]
    c.extras["bowl"] = dict(center=(0.0, -WHISK_D), radius=BOWL_R, rim=BOWL_RIM, fill=BOWL_FILL)
    return c


# ---------------------------------------------------------------------------------
# pinch (one-shot, 84 f): the salt bowl sits at the rat's left (SALT_AT), the egg bowl straight
# ahead. Glance at the salt, a sideways stoop, the left fingers dip into the mound and close on
# a pinch (a little rub to gather), rise and carry it high on an arc over the egg bowl, a
# showy wrist-flourish sprinkle (fingertips rub, three flicks), a satisfied little nod, then
# dust the fingers on the tummy and settle.
# ---------------------------------------------------------------------------------
PINCH_GRAB = 22
PINCH_SPRINKLE = 46


def clip_pinch():
    N = 84
    c = Clip("pinch", N, loop=False)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "chest"}
    sx, sy = SALT_AT
    dip = (sx - 0.038, sy + 0.005, SALT_TOP + 0.018)  # wrist over the near mound, fingers down
    over = (0.014, -0.036, 0.116)  # wrist above the egg bowl's near half
    rest_L = add(W_of("L", (0.0545, 0.002, 0.095)), ARM_HANG)
    c.poses(
        [
            (0, {"arm.L": rest_L, "hand.L": HAND_HANG, "curl.L": (25, 35, 40, 45), "spread.L": 0}, EASE),
            (8, {"arm.L": add(rest_L, (0.006, -0.004, 0.006)), "hand.L": (0, 70, -10)}),
            (16, {"arm.L": W_of("L", (dip[0], dip[1], dip[2] + 0.012)), "hand.L": (40, 40, 30), "curl.L": (5, 10, 40, 50), "spread.L": 10}),
            (20, {"arm.L": W_of("L", dip), "hand.L": (60, 40, 30)}, EASE),
            (PINCH_GRAB, {"arm.L": W_of("L", (dip[0], dip[1], dip[2] - 0.002)), "curl.L": (45, 55, 60, 65), "spread.L": 0}, FAST),
            (26, {"arm.L": W_of("L", (dip[0] - 0.001, dip[1] - 0.001, dip[2] + 0.001)), "hand.L": (55, 40, 30), "curl.L": (50, 58, 62, 66)}),
            (29, {"arm.L": W_of("L", (dip[0] - 0.003, dip[1] - 0.004, dip[2] + 0.012)), "hand.L": (40, 30, 30)}, EASE),
            (37, {"arm.L": W_of("L", (0.026, -0.026, 0.116)), "hand.L": (-20, 20, 40)}),
            (42, {"arm.L": W_of("L", (over[0] + 0.004, over[1] + 0.004, over[2] + 0.006)), "hand.L": (-30, 10, 60)}, EASE),
            (PINCH_SPRINKLE, {"arm.L": W_of("L", over), "hand.L": (20, 10, 70)}, FAST),
            (50, {"arm.L": W_of("L", (over[0] - 0.002, over[1] - 0.002, over[2] - 0.003)), "hand.L": (34, 12, 70)}, FAST),
            (54, {"arm.L": W_of("L", (over[0] + 0.001, over[1], over[2] + 0.002)), "hand.L": (16, 8, 70)}, FAST),
            (58, {"arm.L": W_of("L", (over[0] - 0.002, over[1] - 0.002, over[2] - 0.003)), "hand.L": (36, 12, 70)}, FAST),
            (63, {"arm.L": W_of("L", (0.020, -0.030, 0.112)), "hand.L": (0, 30, 50)}, EASE),
            (70, {"arm.L": W_of("L", (0.016, -0.026, 0.080)), "hand.L": (0, 60, 80)}),
            (73, {"arm.L": W_of("L", (0.014, -0.030, 0.076)), "hand.L": (10, 60, 80)}, FAST),
            (76, {"arm.L": W_of("L", (0.016, -0.026, 0.080)), "hand.L": (0, 60, 80)}, FAST),
            (84, {"arm.L": rest_L, "hand.L": HAND_HANG}, EASE),
        ]
    )
    # fingers: pinch closed while carrying; the sprinkle rubs thumb over index (curl wobble)
    c.poses(
        [
            (29, {"curl.L": (50, 58, 62, 66)}),
            (PINCH_SPRINKLE - 1, {"curl.L": (50, 58, 70, 76)}),
            (PINCH_SPRINKLE + 1, {"curl.L": (30, 36, 70, 76), "spread.L": 4}, FAST),
            (50, {"curl.L": (46, 52, 70, 76)}, FAST),
            (52, {"curl.L": (26, 32, 70, 76)}, FAST),
            (55, {"curl.L": (44, 50, 70, 76)}, FAST),
            (58, {"curl.L": (20, 24, 50, 60), "spread.L": 10}, FAST),
            (66, {"curl.L": (20, 25, 35, 40), "spread.L": 6}),
            (73, {"curl.L": (10, 15, 20, 25)}, FAST),
            (84, {"curl.L": (25, 35, 40, 45), "spread.L": 0}),
        ]
    )
    # right hand: on the hip for balance in the stoop, then a little showman's open palm at the
    # sprinkle, back to rest (chest space)
    rest_R = MX(ARM_HANG)
    c.poses(
        [
            (0, {"arm.R": rest_R, "hand.R": ME(HAND_HANG), "curl.R": (30, 40, 45, 50)}, EASE),
            (16, {"arm.R": MX((-0.030, 0.010, -0.034)), "hand.R": ME((0, 70, 20))}),
            (29, {"arm.R": MX((-0.030, 0.010, -0.034))}, EASE),
            (42, {"arm.R": MX((-0.026, -0.010, -0.016)), "hand.R": ME((-20, 40, -30)), "curl.R": (10, 15, 20, 25), "spread.R": 8}),
            (58, {"arm.R": MX((-0.024, -0.012, -0.012)), "hand.R": ME((-30, 40, -30))}, EASE),
            (70, {"arm.R": MX((-0.016, -0.028, -0.018)), "hand.R": ME((0, 60, -80)), "curl.R": (20, 25, 30, 35), "spread.R": 0}),
            (84, {"arm.R": rest_R, "hand.R": ME(HAND_HANG), "curl.R": (30, 40, 45, 50)}, EASE),
        ]
    )
    c.poses([(0, {"elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)}), (20, {"elbow.L": (1, 0.6, 0.0)}), (40, {"elbow.L": (1, 0.3, -0.6)}), (84, {"elbow.L": ELBOW_BACK})])
    # body: glance -> sideways stoop to the salt (bend left, knees soft, tail out right) ->
    # rise, weight onto the right foot, lean in over the egg bowl -> nod -> settle
    c.poses(
        [
            (0, body(hl=(0, 0, CROUCH), hp=(3, 0, 0), s1=(2, 0, 0), s2=(1, 0, 0), ch=(0, 0, 0), nk=(-4, 0, 0), hd=(-4, 0, 0)), EASE),
            (8, body(hd=(-6, 6, 24), nk=(-4, 2, 8)), EASE),
            (18, body(hl=(-0.006, 0.004, CROUCH - 0.016), hp=(10, 18, 10), s1=(4, 10, 3), s2=(3, 9, 3), ch=(2, 8, 2), nk=(-10, -6, 4), hd=(-18, -12, 10), shL=(0, 22, -16))),
            (PINCH_GRAB, body(hl=(-0.0065, 0.0045, CROUCH - 0.018), hp=(11, 19, 10), s1=(4, 11, 3), s2=(3, 10, 3), ch=(2, 9, 2)), EASE),
            (27, body(hl=(-0.006, 0.004, CROUCH - 0.0165), hp=(10, 18, 10), hd=(-20, -10, 8)), EASE),
            (36, body(hl=(0.001, 0.0, CROUCH + 0.003), hp=(4, -1, 4), s1=(1, -1, 2), s2=(0, -1, 2), ch=(-2, -2, 2), nk=(-6, 0, 0), hd=(-10, -2, 0), shL=(0, 0, -6))),
            (PINCH_SPRINKLE, body(hl=(0.0015, 0.004, CROUCH + 0.0005), hp=(14, -2, -4), s1=(5, -1, -2), s2=(4, -1, -2), ch=(3, -2, -2), nk=(-10, 0, -2), hd=(-16, -6, -8), shL=(0, 0, -20)), FAST),
            (58, body(hl=(0.0012, 0.005, CROUCH), hp=(15, -2, -4), ch=(4, -2, -2), hd=(-14, -8, -8)), EASE),
            (63, body(hl=(0.0, 0.002, CROUCH + 0.001), hp=(4, 0, 0), ch=(-3, 0, 0), nk=(-4, 0, 0), hd=(-10, 4, 2), shL=(0, 0, -8))),
            (66, body(hd=(4, 4, 2), nk=(-1, 0, 0)), FAST),
            (69, body(hd=(-6, 3, 1), nk=(-3, 0, 0)), EASE),
            (72, body(hd=(1, 3, 1), nk=(-2, 0, 0)), EASE),
            (84, body(hl=(0, 0, CROUCH), hp=(3, 0, 0), s1=(2, 0, 0), s2=(1, 0, 0), ch=(0, 0, 0), nk=(-4, 0, 0), hd=(-4, 0, 0), shL=(0, 0, 0)), EASE),
        ]
    )
    c.lags.update({"head": 1.4, "neck": 0.8, "chest": 0.4})
    fl = lambda l, r: {"foot.L": (0.005, -0.002, 0, 14, l[0], l[1]), "foot.R": MF((0.004, 0.004, 0, 12, r[0], r[1]))}
    c.poses([(0, fl((0, 0), (0, 0))), (10, fl((0, 0), (0, 0)), EASE), (18, fl((0, 0), (10, -4))), (27, fl((0, 0), (10, -4)), EASE), (36, fl((6, -2), (0, 0)), EASE), (PINCH_SPRINKLE, fl((14, -6), (0, 0))), (60, fl((12, -6), (0, 0)), EASE), (66, fl((0, 0), (0, 0)), FAST)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (18, {"tail": (16, -20, 20, -24, 14, -30)}), (36, {"tail": (-4, 8, 12, 14, 10, 24)}), (PINCH_SPRINKLE, {"tail": (-2, 14, 14, 22, 12, 40)}, FAST), (60, {"tail": (-4, 4, 12, 8, 10, 14)}), (84, {"tail": (-6, 6, 10, 10, 10, 20)}, EASE)])
    c.tail_lag = 1.8
    ears(c, [(0, (0, 0), (0, 0)), (8, (6, -2), (2, 0)), (18, (-6, 4), (-10, -4)), (36, (-4, 2), (-2, -2)), (PINCH_SPRINKLE, (14, -4), (16, 4), FAST), (56, (4, 0), (6, 0)), (66, (-10, 4), (-8, -4), FAST), (72, (2, 0), (2, 0)), (84, (0, 0), (0, 0), EASE)])
    c.poses([(0, {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}), (40, {"nose": (0, 0, 0)}), (42, {"nose": (-10, 0, 0), "whiskers.L": (-8, 0, 5), "whiskers.R": (-8, 0, -5)}, FAST), (44, {"nose": (0, 0, 0), "whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0)})])
    c.poses(
        [
            (0, {"face.smile": 0.2, "face.brow_up": 0.1, "face.brow_angry": 0.0, "face.mouth_open": 0.0, "face.blink_L": 0.0, "face.blink_R": 0.0, "face.sniff": 0.0}),
            (16, {"face.brow_angry": 0.3, "face.brow_up": 0.0, "face.smile": 0.0}),
            (PINCH_GRAB, {"face.brow_angry": 0.4}),
            (34, {"face.brow_angry": 0.0, "face.brow_up": 0.5, "face.smile": 0.4}),
            (42, {"face.sniff": 0.6}, FAST),
            (44, {"face.sniff": 0.0}),
            (PINCH_SPRINKLE, {"face.smile": 0.7, "face.brow_up": 0.8, "face.mouth_open": 0.3}, FAST),
            (58, {"face.smile": 0.8, "face.mouth_open": 0.1, "face.brow_up": 0.4}),
            (64, {"face.blink_L": 0.0, "face.blink_R": 0.0}),
            (66, {"face.blink_L": 0.9, "face.blink_R": 0.9, "face.smile": 1.0}, FAST),
            (70, {"face.blink_L": 0.85, "face.blink_R": 0.85}),
            (74, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.6, "face.brow_up": 0.2}),
            (84, {"face.smile": 0.3, "face.brow_up": 0.1}),
        ]
    )
    c.events += [(PINCH_GRAB, "grab", {"hand": "L", "what": "salt"}), (PINCH_SPRINKLE, "sprinkle", {"hand": "L"}), (52, "sprinkle", {"hand": "L"}), (58, "sprinkle", {"hand": "L"})]
    c.extras["noBlink"] = [[40 / L.FPS, 62 / L.FPS]]
    c.extras["bowl"] = dict(center=(0.0, -PINCH_D), radius=BOWL_R, rim=BOWL_RIM, fill=BOWL_FILL)
    c.extras["salt"] = dict(center=SALT_AT, radius=SALT_R, rim=SALT_RIM, top=SALT_TOP)
    return c


CLIPS = [clip_crack, clip_toss, clip_whisk, clip_pinch]
