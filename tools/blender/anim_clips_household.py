"""Household unit clips (animation track): the sink, the sweeper, the rope team, the lookout,
the napper, the shared meal, the fridge door and the compost tip. SPEC §18, §20, §21.

Clips: scrub, dry, sweep, rope_lower, rope_haul (+ _b variants for the anchor rat behind),
lookout, sleep, wake, eat, eat_b, eat_c, door_pull, tip_bin.

Conventions (see anim_lib): Blender armature axes, the character faces -Y, +X is its left,
+Z up. D-space eulers: +x flexes forward, +y bends left, +z turns left. Arm targets in root
space go through W_of(). Tool frames follow SPEC §16 semantics: tool +Y runs along the long
axis toward the working end (dyn +Z), tool +Z is the top (dyn +Y).

Every reach-sensitive number is a named constant below, so a §20 proportion change is a
constant edit plus a rebuild. Station geometry (bowl, shelf edge, glass, door) is also written
to the clip meta (`station`), and the household sheet page draws the scenery from it.
"""
from anim_common import *
from anim_clips_core import STAND, STOOP, FEET, manip_base, two_hand

# ---------------------------------------------------------------------------------
# Real-rig measurements (rat.glb @ the household milestone; §20 may change them)
# ---------------------------------------------------------------------------------
SHOULDER = (0.0165, 0.002, 0.095)   # upper_arm head, left side (root space)
ARM_REACH = 0.038                    # shoulder -> wrist at full stretch (upper arm + forearm)
HAND_LEN = 0.019                     # wrist -> fingertip
EYE = (0.0135, -0.031, 0.141)        # eye.L head
NOSE = (0.0, -0.0575, 0.128)         # nose bone head (the ball reaches ~6 mm further)
HIP_Z = 0.05

# ---------------------------------------------------------------------------------
# Station geometry (root space of the acting rat; metres)
# ---------------------------------------------------------------------------------
BOWL_R = 0.060        # serving bowl radius (director stand-in; props may resize)
BOWL_H = 0.057        # serving bowl rim height
WASH_D = 0.103        # washer/dryer root -> bowl centre (near rim 4 cm ahead: clears the belly)
SPONGE_LEN = 0.050    # sponge long axis, held at both ends
TOWEL_LEN = 0.040     # bunched tea-towel wad, held at both ends
BRUSH_LEN = 0.175     # pastry brush: dyn origin (handle end) -> bristle tip
BRUSH_CHOKE = 0.075   # right hand this far down the handle from the end (the butt clears the shoulder)
BRUSH_L = 0.040       # left hand further down the handle, toward the bristles
ROPE_EDGE = 0.15      # front rope rat root -> shelf edge (where the twine goes over)
ROPE_GAP = 0.075      # anchor rat stands this far behind the front rat
ROPE_H = 0.074        # twine height at the front rat's hands
GLASS = 0.069         # lookout root -> window glass
DOOR_D = 0.060        # door_pull root -> door edge face
EAT_D = 0.110         # eater root -> bowl centre (seated); eat_b sits back further
EAT_B_D = 0.125
EAT_SIT = -0.030      # hips drop when sitting on the haunches
LOAD_H = 0.205        # bottom of a head-carried load above the root (tip_bin)

FPS = L.FPS
SPONGE, TOWEL, BRUSH, COMPOST = "sponge", "towel", "brush", "compost"


def ring(fn, N, phase_keys):
    """channel driven by fn(phase) where the phase (radians) is itself an eased curve over
    frames; lets circles speed up and slow down without corner hesitations."""
    ph = Curve(phase_keys, None)

    def f(fr):
        fr = fr % N
        return fn(ph(fr))

    return f


def nod(keys, chan, amp):
    return [(f, tuple(a * amp for a in v), m) for f, v, m in keys]


def ears(c, keys, lagL=1.5, lagR=2.5):
    """keys: [(frame, (l_pitch, l_turn), (r_pitch, r_turn), mode)]"""
    keys = [tuple(k) + ("auto",) * (4 - len(k)) for k in keys]
    c.poses([(f, {"ear_01.L": (a[0], 0, a[1]), "ear_01.R": (b[0], 0, b[1]), "ear_02.L": (a[0] * 0.6, 0, 0), "ear_02.R": (b[0] * 0.6, 0, 0)}, m) for f, a, b, m in keys])
    c.lags.update({"ear_01.L": lagL, "ear_01.R": lagR, "ear_02.L": lagL + 1, "ear_02.R": lagR + 1})


def whisk(c, frames, amp=12):
    """quick nose/whisker twitches at the given frames"""
    w0 = {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}
    tw = lambda a: {"whiskers.L": (-a, 0, a * 0.6), "whiskers.R": (-a, 0, -a * 0.6), "nose": (-a * 0.8, 0, 0)}
    keys = [(0, w0, EASE)]
    for f in frames:
        keys += [(f - 1.5, w0), (f, tw(amp), FAST), (f + 1.5, w0)]
    c.poses(keys)


# =================================================================================
# SCRUB — the washer leans over the bowl rim and scrubs the inside wall with a sponge in
# both hands. Two big pressured circles, a stubborn spot (four small hard scrubs, cheeks
# puffed), a lean-in inspection with a sniff, one more satisfied circle back to the start.
# The pelvis pushes back as the arms push forward (counter-weight); hips rock with the
# circles; the chest counter-turns; ears and tail overlap.
# =================================================================================
def clip_scrub():
    N = 96
    c = Clip("scrub", N)
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    h = SPONGE_LEN / 2 - 0.004
    c.grips = {"R": dict(offset=(0, h, 0), roll=-90), "L": dict(offset=(0, -h, 0), roll=90)}
    c.tool_side, c.tool_name = "R", SPONGE
    # scrubbed patch: the near rim and the upper outer wall; the sponge's scrub face (tool -Z)
    # pressed onto it, its centre half a sponge-thickness off the surface on the rat's side
    rim_y = -(WASH_D - BOWL_R)
    P0 = Vector((0.0, rim_y + 0.008, BOWL_H - 0.007))
    ex, ez = Vector((1, 0, 0)), Vector((0, 0.35, 0.94)).normalized()   # across, up the wall
    phase_big = Curve([(0, 0.0, "lin"), (18, 2 * math.pi, "lin"), (36, 4 * math.pi, "lin")], None)
    phase_small = Curve([(36, 0.0, "lin"), (56, 8 * math.pi, "lin")], None)
    phase_end = Curve([(72, 0.0, EASE), (96, 2 * math.pi, EASE)], None)
    spot = P0 + ex * 0.008
    insp = Curve([(0, 0.0, EASE), (54, 0.0, EASE), (60, 1.0, EASE), (68, 1.0, EASE), (74, 0.0, EASE), (96, 0.0)], N)
    hard = Curve([(0, 0.0, EASE), (36, 0.0, EASE), (39, 1.0, FAST), (53, 1.0, EASE), (57, 0.0, EASE), (96, 0.0)], N)

    def phase(fr):
        fr = fr % N
        if fr < 36:
            return phase_big(fr), 1.0
        if fr < 56:
            return phase_small(fr), 0.3
        if fr < 72:
            return 0.0, 0.0
        return phase_end(fr), 1.0

    def path(fr):
        fr = fr % N
        a, k = phase(fr)
        if 36 <= fr < 56:
            e = min(1, (fr - 36) / 3) * min(1, (56 - fr) / 3)
            return spot + ex * (0.0035 * e * math.cos(a)) + ez * (0.0025 * e * math.sin(a))
        if 56 <= fr < 72:
            u = (fr - 56) / 16
            lift = math.sin(math.pi * u) ** 2
            return spot + Vector((0, 0.010, 0.006)) * lift     # sponge eased off the rim while it looks
        r = 1.0 if fr < 36 else (fr - 72) / 24
        cen = P0.lerp(spot, 0) if fr < 36 else spot.lerp(P0, min(1, (fr - 72) / 8))
        return cen + ex * (0.013 * math.cos(a)) + ez * (0.0055 * math.sin(a))

    def tool(fr):
        p = path(fr)
        a, k = phase(fr % N)
        tw = 0.18 * k * math.sin(a)     # the sponge rolls a touch with the stroke (wrist action)
        return tool_from_dir(p, (1, 0, tw), (0, 0.94, -0.35))

    c.fn("tool", tool)
    sx = lambda fr: math.cos(phase(fr)[0]) * phase(fr)[1]
    sz = lambda fr: math.sin(phase(fr)[0]) * phase(fr)[1]
    c.fn("hips.loc", lambda fr: (0.0025 * sx(fr), 0.007 + 0.0015 * sz(fr) - 0.003 * insp(fr) + 0.0015 * hard(fr), CROUCH - 0.006 - 0.0012 * sz(fr) - 0.002 * hard(fr)))
    c.fn("hips", lambda fr: (16 + 2 * sz(fr) - 2 * insp(fr), -2.5 * sx(fr), 6 * sx(fr)))
    c.fn("spine_01", lambda fr: (5 + 1.5 * sz(fr) + 1 * insp(fr), -1 * sx(fr), -2 * sx(fr)))
    c.fn("spine_02", lambda fr: (4 + 1 * sz(fr) + 1 * insp(fr) + 2 * hard(fr), -1 * sx(fr), -2.5 * sx(fr)))
    c.fn("chest", lambda fr: (3 + 2 * sz(fr) + 2 * insp(fr) + 3 * hard(fr), -1.5 * sx(fr), -4 * sx(fr)))
    c.fn("neck", lambda fr: (-8 - 3 * hard(fr), 0, 2 * sx(fr)))
    c.fn("head", lambda fr: (-16 + 6 * insp(fr) - 3 * hard(fr), 8 * insp(fr), 3 * sx(fr) + 12 * insp(fr)))
    c.lags.update({"spine_01": 1, "spine_02": 2, "chest": 3, "neck": 4, "head": 5})
    fL = (0.004, 0.004, 0, 12, 0, 0)
    fR = MF((0.004, -0.010, 0, 14, 0, 0))
    c.fn("foot.L", lambda fr: fL[:4] + (max(0.0, -sx(fr)) ** 2 * 7 * (1 - insp(fr)), 0))
    c.fn("foot.R", lambda fr: fR[:4] + (max(0.0, sx(fr)) ** 2 * 7 * (1 - insp(fr)) + 9 * insp(fr), -4 * insp(fr)))
    c.lags.update({"foot.L": 2, "foot.R": 2})
    c.poses([(0, {"elbow.L": (1.0, 0.5, -0.4), "elbow.R": (-1.0, 0.5, -0.4), "curl.L": (70, 75, 80, 80), "curl.R": (70, 75, 80, 80)})])
    c.fn("tail", lambda fr: (-4, -10 * sx(fr - 3), 8, -18 * sx(fr - 3), 10, -30 * sx(fr - 3)))
    c.tail_lag = 1.8
    ears(c, [(0, (-4, 4), (-4, -4), EASE), (36, (-4, 4), (-4, -4), EASE), (39, (-14, 8), (-12, -8), FAST), (54, (-12, 8), (-12, -8), EASE), (60, (10, -2), (6, 2), EASE), (66, (10, -2), (14, 4), EASE), (76, (-4, 4), (-4, -4), EASE)])
    whisk(c, [62, 65], 12)
    c.poses([
        (0, {"face.brow_down": 0.35, "face.smile": 0.15, "face.cheek_puff": 0.0, "face.mouth_open": 0.08, "face.sniff": 0.0, "face.brow_up": 0.0, "face.brow_angry": 0.0}),
        (36, {"face.brow_down": 0.35, "face.cheek_puff": 0.0, "face.brow_angry": 0.0}),
        (39, {"face.brow_down": 0.0, "face.brow_angry": 0.55, "face.cheek_puff": 0.85, "face.mouth_open": 0.0}, FAST),
        (54, {"face.brow_angry": 0.5, "face.cheek_puff": 0.8}),
        (58, {"face.brow_angry": 0.0, "face.cheek_puff": 0.0, "face.brow_up": 0.4}, FAST),
        (62, {"face.sniff": 1.0}, FAST), (63.5, {"face.sniff": 0.2}), (65, {"face.sniff": 0.9}, FAST),
        (70, {"face.sniff": 0.0, "face.smile": 0.65, "face.brow_up": 0.5, "face.brow_down": 0.0}),
        (84, {"face.smile": 0.3, "face.brow_up": 0.1, "face.brow_down": 0.2}),
        (95, {"face.brow_down": 0.35, "face.smile": 0.15, "face.brow_up": 0.0, "face.mouth_open": 0.08}),
    ])
    c.events += [(0, "contact", {"bone": "prop.R"}), (40, "scrub", {}), (62, "inspect", {})]
    c.extras["station"] = dict(kind="bowl", center=(0, -WASH_D, 0), r=BOWL_R, h=BOWL_H)
    return c


# =================================================================================
# DRY — the dryer wipes the outside of the bowl with the bunched corner of the tea towel:
# long, arcing two-handed wipes from the rim down the near wall, alternating left and right
# with a weight transfer, then a little polishing circle on the rim and a satisfied check
# with the head tilted (a squeak = a quick double whisker twitch).
# =================================================================================
def clip_dry():
    N = 104
    c = Clip("dry", N)
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    h = TOWEL_LEN / 2 - 0.004
    c.grips = {"R": dict(offset=(0, h, 0), roll=-90), "L": dict(offset=(0, -h, 0), roll=90)}
    c.tool_side, c.tool_name = "R", TOWEL
    by = -WASH_D
    # wiping band: the rim top and the upper outer wall on the near side (±16° round the rim)
    rimp = lambda ang, dz=0.0, out=0.0: Vector((math.sin(math.radians(ang)) * (BOWL_R + 0.007 + out), by + math.cos(math.radians(ang)) * (BOWL_R + 0.007 + out), BOWL_H - 0.006 + dz))
    keys = [
        (0, rimp(14, 0.000), EASE),          # on the rim, to the right (character's right = -x)
        (8, rimp(8, -0.006), "auto"),
        (16, rimp(0, -0.008), "auto"),       # dipping down the outer wall mid-stroke
        (22, rimp(-8, -0.005), "auto"),
        (30, rimp(-15, 0.001), EASE),        # far left of the stroke
        (38, rimp(-8, -0.006), "auto"),
        (46, rimp(0, -0.008), "auto"),
        (52, rimp(8, -0.004), "auto"),
        (58, rimp(4, 0.000), EASE),          # back to the rim for a polish
        (62, rimp(8, 0.002, 0.003), "auto"),
        (66, rimp(1, 0.003, -0.001), "auto"),
        (70, rimp(-5, 0.001, 0.003), "auto"),
        (74, rimp(3, 0.000), EASE),
        (84, rimp(6, 0.020, 0.012), EASE),   # lifted off: the check
        (96, rimp(10, 0.008, 0.006), EASE),
        (104, rimp(14, 0.000), EASE),
    ]
    pc = Curve([(f, tuple(p), m) for f, p, m in keys], N)

    def tool(fr):
        p = Vector(pc(fr))
        # wad pressed over the rim, its long axis along the rim tangent, top toward the rat
        ang = math.atan2(p.x, p.y - by)
        return tool_from_dir(p, (math.cos(ang), -math.sin(ang), 0.0), (0, 0.85, 0.5))

    c.fn("tool", tool)
    side = Curve([(0, -1.0, EASE), (16, -0.6), (30, 1.0, EASE), (46, 0.6), (58, 0.0, EASE), (84, -0.3, EASE), (104, -1.0, EASE)], N)
    down = Curve([(0, 0.0, EASE), (16, 1.0, EASE), (30, 0.0, EASE), (46, 1.0, EASE), (58, 0.2, EASE), (74, 0.2, EASE), (84, -0.6, EASE), (96, -0.2, EASE), (104, 0.0, EASE)], N)
    s, d = (lambda fr: side(fr)), (lambda fr: down(fr))
    c.fn("hips.loc", lambda fr: (-0.004 * s(fr), 0.006 - 0.002 * d(fr), CROUCH - 0.004 - 0.006 * d(fr)))
    c.fn("hips", lambda fr: (14 + 4 * d(fr), 3 * s(fr), -9 * s(fr)))
    c.fn("spine_01", lambda fr: (5 + 2 * d(fr), 1 * s(fr), -4 * s(fr)))
    c.fn("spine_02", lambda fr: (4 + 2 * d(fr), 1 * s(fr), -4 * s(fr)))
    c.fn("chest", lambda fr: (3 + 3 * d(fr), 2 * s(fr), -6 * s(fr)))
    look = Curve([(0, 0.0, EASE), (76, 0.0, EASE), (84, 1.0, EASE), (94, 1.0, EASE), (102, 0.0, EASE)], N)
    c.fn("neck", lambda fr: (-8 - 2 * d(fr) + 4 * look(fr), 0, 2 * s(fr)))
    c.fn("head", lambda fr: (-16 - 2 * d(fr) + 6 * look(fr), -10 * look(fr), 4 * s(fr) - 8 * look(fr)))
    c.lags.update({"hips": 1, "spine_01": 1.5, "spine_02": 2, "chest": 2.5, "neck": 3.5, "head": 4.5, "hips.loc": 1})
    fL = (0.005, 0.004, 0, 14, 0, 0)
    fR = MF((0.005, -0.008, 0, 16, 0, 0))
    c.fn("foot.L", lambda fr: fL[:4] + (max(0.0, -s(fr)) * 9, -3 * max(0.0, -s(fr))))
    c.fn("foot.R", lambda fr: fR[:4] + (max(0.0, s(fr)) * 9, -3 * max(0.0, s(fr))))
    c.lags.update({"foot.L": 3, "foot.R": 3})
    c.poses([(0, {"elbow.L": (1.0, 0.4, -0.5), "elbow.R": (-1.0, 0.4, -0.5), "curl.L": (75, 80, 85, 85), "curl.R": (75, 80, 85, 85)})])
    c.fn("tail", lambda fr: (-5, 12 * s(fr - 4), 8, 20 * s(fr - 4), 12, 34 * s(fr - 4)))
    c.tail_lag = 2.2
    ears(c, [(0, (0, 3), (0, -3), EASE), (30, (-6, 5), (2, -2), EASE), (58, (0, 3), (0, -3), EASE), (84, (12, -4), (4, 4), EASE), (90, (6, 0), (14, 2), FAST), (100, (0, 3), (0, -3), EASE)])
    whisk(c, [87, 89.5], 10)
    c.poses([
        (0, {"face.smile": 0.35, "face.brow_up": 0.0, "face.sniff": 0.0, "face.blink_L": 0, "face.blink_R": 0}),
        (16, {"face.smile": 0.25, "face.cheek_puff": 0.25}), (30, {"face.cheek_puff": 0.0, "face.smile": 0.35}),
        (46, {"face.cheek_puff": 0.25, "face.smile": 0.25}), (58, {"face.cheek_puff": 0.0, "face.smile": 0.3}),
        (84, {"face.brow_up": 0.6, "face.smile": 0.5}), (87, {"face.sniff": 0.8}, FAST), (88.5, {"face.sniff": 0.1}), (89.5, {"face.sniff": 0.8}, FAST),
        (92, {"face.sniff": 0.0, "face.smile": 0.9, "face.blink_L": 0.55, "face.blink_R": 0.55}),
        (98, {"face.smile": 0.6, "face.blink_L": 0.0, "face.blink_R": 0.0, "face.brow_up": 0.2}),
        (104, {"face.smile": 0.35, "face.brow_up": 0.0}),
    ])
    c.extras["noBlink"] = [[88 / FPS, 99 / FPS]]
    c.events += [(0, "contact", {"bone": "prop.R"}), (90, "squeak", {})]
    c.extras["station"] = dict(kind="bowl", center=(0, -WASH_D, 0), r=BOWL_R, h=BOWL_H)
    return c


# =================================================================================
# SWEEP — pastry brush as a broom, both hands on the handle (right above, left below).
# Rhythm: swish-swish (two strokes, right to left, the bristles dragging and flicking), then
# a step: the rat shuffles forward-left after the crumbs (a full step cycle of the feet in
# place, the director advancing the root between loops is not needed: the step lands back).
# Strokes: set the head down on the right (contact, bristles splay), drag across with the
# body turning through (weight right -> left), flick up at the end (follow-through), loop
# back on a high arc. Head watches the crumbs; tail counters.
# =================================================================================
def clip_sweep():
    N = 60
    c = Clip("sweep", N)
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.arm_space = {"L": "root", "R": "root"}
    c.grips = {"R": dict(offset=(0, -BRUSH_CHOKE, 0), roll=-90), "L": dict(offset=(0, -BRUSH_CHOKE - BRUSH_L, 0), roll=90)}
    c.tool_side, c.tool_name = "R", BRUSH
    # bristle tip path on the counter (root space), and the grip path near the chest
    tip_keys = [
        (0, (-0.040, -0.120, 0.004), HIT),    # set down, right
        (4, (-0.030, -0.126, 0.002), "auto"),
        (11, (0.034, -0.130, 0.002), "auto"),  # drag across
        (15, (0.060, -0.118, 0.022), FAST),    # flick
        (21, (0.010, -0.112, 0.040), "auto"),  # loop back high
        (26, (-0.034, -0.122, 0.006), EASE),
        (27, (-0.036, -0.122, 0.004), HIT),    # second stroke
        (31, (-0.026, -0.128, 0.002), "auto"),
        (38, (0.038, -0.132, 0.002), "auto"),
        (42, (0.064, -0.120, 0.024), FAST),
        (50, (0.012, -0.110, 0.046), "auto"),  # carry back while stepping
        (57, (-0.036, -0.118, 0.010), EASE),
    ]
    tip = Curve(tip_keys, N)
    # right-hand path (beside the belly, right of the centre line); the handle runs from the
    # bristles up through the hands and past the right shoulder
    grip_keys = [
        (0, (-0.026, -0.030, 0.064), EASE),
        (11, (-0.012, -0.036, 0.060), "auto"),
        (15, (-0.006, -0.034, 0.066), "auto"),
        (21, (-0.018, -0.028, 0.072), "auto"),
        (27, (-0.026, -0.030, 0.064), EASE),
        (38, (-0.012, -0.036, 0.060), "auto"),
        (42, (-0.006, -0.034, 0.066), "auto"),
        (50, (-0.018, -0.026, 0.074), "auto"),
    ]
    grip = Curve(grip_keys, N)
    c.lags["tool"] = 0

    def tool(fr):
        g, t = Vector(grip(fr)), Vector(tip(fr))
        d = (t - g).normalized()
        o = t - d * BRUSH_LEN          # dyn origin (handle end): BRUSH_CHOKE behind the right hand
        return tool_from_dir(o, d, (0, 0.2, 1))

    c.fn("tool", tool)
    sw = Curve([(0, -1.0, HIT), (11, 0.6), (15, 1.0, FAST), (24, -0.6), (27, -1.0, HIT), (38, 0.6), (42, 1.0, FAST), (52, 0.0), (60, -1.0)], N)
    s = lambda fr: sw(fr)
    step = Curve([(0, 0.0), (42, 0.0, EASE), (48, 1.0), (54, 0.4), (59.9, 0.0, EASE)], N)
    c.fn("hips.loc", lambda fr: (-0.004 * s(fr), 0.006 - 0.003 * step(fr), CROUCH - 0.006 - 0.002 * abs(s(fr)) + 0.002 * step(fr)))
    c.fn("hips", lambda fr: (16, 3 * s(fr), 10 * s(fr)))
    c.fn("spine_01", lambda fr: (5, 1 * s(fr), 4 * s(fr)))
    c.fn("spine_02", lambda fr: (4, 1 * s(fr), 4 * s(fr)))
    c.fn("chest", lambda fr: (3, 2 * s(fr), 6 * s(fr)))
    c.fn("neck", lambda fr: (-12, 0, -6 * s(fr)))
    c.fn("head", lambda fr: (-16, -2 * s(fr), -8 * s(fr)))
    c.lags.update({"hips": 0.5, "spine_01": 1, "spine_02": 1.5, "chest": 2, "neck": 3, "head": 3.5})
    # feet: planted wide; on the carry-back the left foot steps out and back (a shuffle in
    # place, like following the crumbs), the right heel lifts as the weight goes left
    stepL = Curve([(0, 0.0, EASE), (43, 0.0, EASE), (47, 0.5), (51, 1.0, EASE), (55, 0.5), (58, 0.0, HIT)], N)
    c.fn("foot.L", lambda fr: (0.008 + 0.010 * math.sin(math.pi * min(1, stepL(fr))) * 0, 0.004 - 0.018 * math.sin(math.pi * stepL(fr) / 1.0) * (1 if stepL(fr) < 1 else 1), 0.009 * math.sin(math.pi * stepL(fr)), 16, 20 * math.sin(math.pi * stepL(fr)) * (1 - stepL(fr)) - 10 * math.sin(math.pi * stepL(fr)) * stepL(fr), 0))
    c.fn("foot.R", lambda fr: MF((0.008, -0.010, 0, 18, max(0.0, s(fr)) * 10, -2 * max(0.0, s(fr)))))
    c.poses([(0, {"elbow.L": (1.0, 0.3, -0.6), "elbow.R": (-1.0, 0.6, -0.2), "curl.L": (70, 75, 80, 85), "curl.R": (75, 80, 85, 85)})])
    c.fn("tail", lambda fr: (-4, -14 * s(fr - 3), 8, -22 * s(fr - 3), 12, -36 * s(fr - 3)))
    c.tail_lag = 1.6
    ears(c, [(0, (4, 0), (4, 0), HIT), (3, (-8, 4), (-6, -4), FAST), (15, (8, -2), (6, 2), FAST), (27, (4, 0), (4, 0), HIT), (30, (-8, 4), (-6, -4), FAST), (42, (8, -2), (6, 2), FAST), (52, (0, 0), (0, 0), EASE)])
    c.poses([(0, {"face.smile": 0.35, "face.cheek_puff": 0.2, "face.brow_up": 0.0}), (11, {"face.cheek_puff": 0.5}), (15, {"face.cheek_puff": 0.0, "face.smile": 0.5}, FAST), (27, {"face.cheek_puff": 0.2, "face.smile": 0.35}), (38, {"face.cheek_puff": 0.5}), (42, {"face.cheek_puff": 0.0, "face.smile": 0.55, "face.brow_up": 0.3}, FAST), (52, {"face.brow_up": 0.0, "face.smile": 0.4})])
    c.events += [(0, "contact", {"bone": "prop.R"}), (15, "flick", {}), (27, "contact", {"bone": "prop.R"}), (42, "flick", {}), (58, "step", {})]
    c.extras["station"] = dict(kind="crumbs", line=((-0.04, -0.125), (0.10, -0.13)))
    return c


# =================================================================================
# ROPE — hand over hand on the kitchen twine at the shelf edge. The twine runs from the hands
# forward and down over the edge to the sugar jar. Front rat (rope_lower / rope_haul) and the
# anchor rat behind it (… _b, higher hands, deeper lean). The director plays them half a
# cycle apart so one hand is always moving the rope. The jar's weight shows in the lean back:
# hips behind the heels, the front foot braced toe-up, a dip of the pelvis on every pull.
#   lower: the gripping hand rides forward as the rope pays out, the free hand reaches back
#          and re-grips behind; controlled, braking, careful (brow worried, eyes on the edge).
#   haul:  the far hand grabs forward, the body throws back, the hand pulls to the hip; the
#          other hand slides forward to re-grip. Big effort, cheek puffs on each pull.
# =================================================================================
def rope_line(back):
    """twine in root space: height at a point y (forward is -y). For the anchor rat (back=1)
    the same line is evaluated ROPE_GAP further back (so its hands are higher)."""
    y_edge = -ROPE_EDGE - back * ROPE_GAP
    slope = ROPE_H / ROPE_EDGE
    return lambda y: max(0.0, (y - y_edge) * slope), y_edge


def rope_clip(name, mode, back):
    N = 48
    c = Clip(name, N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    H, y_edge = rope_line(back)
    lean = 1.0 + 0.35 * back
    # hand stations along the rope: near (close to the belly) and far (reaching forward)
    yn, yf = -0.020 - 0.004 * back, -0.056 - 0.004 * back
    if mode == "haul":
        # R grabs far at f0, pulls to near by f16 (pull), slides forward to far by f24...
        # L the same half a cycle later. Hands slightly to either side of the twine.
        kR = [(0, yf, EASE), (4, yf - 0.002, "auto"), (16, yn, FAST), (24, yn + 0.004, EASE), (40, yf + 0.004, "auto"), (46, yf, EASE)]
        kL = [(f + 24 if f + 24 < N else f + 24 - N, y, m) for f, y, m in kR]
        pulls = [(16, "pull", {}), (40, "pull_b", {})]
    else:
        # lower: R holds near and rides forward with the paying-out rope (f0-20), lets go and
        # swings back to near (f20-32) while L holds; then L rides forward…
        kR = [(0, yn, EASE), (20, yf, "lin"), (24, yf + 0.003, EASE), (32, yn - 0.004, "auto"), (40, yn + 0.002, EASE), (46, yn, EASE)]
        kL = [(f + 24 if f + 24 < N else f + 24 - N, y, m) for f, y, m in kR]
        pulls = [(20, "pull", {}), (44, "pull_b", {})]
    cR, cL = Curve(kR, N), Curve(kL, N)
    # free hand (off the rope) arcs above it; gripping hand sits on it
    def on_rope(side_curve, grip_curve, sx):
        def f(fr):
            y = side_curve(fr)
            g = grip_curve(fr)
            return W_of("L" if sx > 0 else "R", (sx * 0.006, y, H(y) + 0.003 + 0.010 * (1 - g)))
        return f

    # grip state: 1 = closed on the twine
    if mode == "haul":
        gR = Curve([(0, 1.0, EASE), (17, 1.0), (20, 0.0, FAST), (38, 0.0), (42, 1.0, FAST), (47.9, 1.0)], N)
    else:
        gR = Curve([(0, 1.0, EASE), (20, 1.0), (23, 0.0, FAST), (30, 0.0), (34, 1.0, FAST), (47.9, 1.0)], N)
    gL = lambda fr: gR(fr - 24)
    c.fn("arm.R", on_rope(cR, gR, -1))
    c.fn("arm.L", on_rope(cL, gL, 1))
    c.fn("curl.R", lambda fr: tuple(25 + 60 * gR(fr) + d for d in (0, 4, 8, 10)))
    c.fn("curl.L", lambda fr: tuple(25 + 60 * gL(fr) + d for d in (0, 4, 8, 10)))
    c.poses([(0, {"hand.L": (-10, 30, -90), "hand.R": ME((-10, 30, -90)), "elbow.L": (1.0, 0.8, -0.5), "elbow.R": (-1.0, 0.8, -0.5)})])
    # effort pulse: the pelvis dips and throws back on each pull (haul) / brakes (lower)
    pk = [16, 40] if mode == "haul" else [20, 44]
    if mode == "haul":
        e = Curve([(pk[0] - 12, 0.0, EASE), (pk[0], 1.0, FAST), (pk[0] + 6, 0.5), (pk[1] - 12, 0.0, EASE), (pk[1], 1.0, FAST), (pk[1] + 6 - N, 0.5)], N)
    else:
        e = Curve([(pk[0] - 14, 0.2, EASE), (pk[0], 0.8, EASE), (pk[0] + 4, 1.0, FAST), (pk[0] + 10, 0.3), (pk[1] - 14, 0.2, EASE), (pk[1], 0.8, EASE), (pk[1] + 4 - N, 1.0, FAST), (pk[1] + 10 - N, 0.3)], N)
    tw = Curve([(0, 1.0, EASE), (24, -1.0, EASE)], N)  # which hand leads -> chest twist
    base_lean = (-28 if mode == "haul" else -22) * lean
    c.fn("hips.loc", lambda fr: (0.0006 * tw(fr), 0.016 * lean + 0.005 * e(fr), CROUCH - 0.012 * lean - 0.005 * e(fr)))
    c.fn("hips", lambda fr: (base_lean - 7 * e(fr), 1.5 * tw(fr), -5 * tw(fr)))
    # the trunk stays in line with the leaning pelvis (a straight board leaning back against the
    # load); only the head comes forward to watch the edge
    c.fn("spine_01", lambda fr: (2 + 2 * e(fr), 0, -2 * tw(fr)))
    c.fn("spine_02", lambda fr: (1 + 2 * e(fr), 0, -2 * tw(fr)))
    c.fn("chest", lambda fr: (3 + 2 * e(fr) - 2 * back, 1 * tw(fr), -5 * tw(fr)))
    look_down = 1.0 if mode == "lower" else 0.4
    c.fn("neck", lambda fr: (8 + 4 * look_down, 0, 2 * tw(fr)))
    c.fn("head", lambda fr: (8 + 10 * look_down - 6 * e(fr), -2 * tw(fr), 3 * tw(fr)))
    c.lags.update({"hips": 1, "spine_01": 1.5, "chest": 2.5, "neck": 3, "head": 4, "hips.loc": 1})
    # braced stance: left foot forward, toe up against the pull; right foot back, flat
    fL = (0.007, -0.024 - 0.004 * back, 0, 10, -18 - 4 * back, 10)
    fR = MF((0.007, 0.018, 0, 20, 0, 0))
    c.fn("foot.L", lambda fr: fL[:4] + (fL[4] - 4 * e(fr), fL[5] + 2 * e(fr)))
    c.fn("foot.R", lambda fr: fR[:4] + (3 * e(fr), 0))
    c.poses([(0, {"knee.L": (0.3, -1, 0.2), "knee.R": (-0.25, -1, 0.3)})])
    c.fn("tail", lambda fr: (14 + 6 * e(fr), 6 * tw(fr), 18, 10 * tw(fr), 12, 16 * tw(fr)))
    c.tail_lag = 2.0
    c.fn("ear_01.L", lambda fr: (-10 - 8 * e(fr - 2), 0, 6))
    c.fn("ear_01.R", lambda fr: (-10 - 8 * e(fr - 3), 0, -6))
    if mode == "haul":
        c.face["cheek_puff"] = lambda fr: 0.25 + 0.7 * e(fr)
        c.face["brow_angry"] = lambda fr: 0.45 + 0.35 * e(fr)
        c.face["blink_L"] = lambda fr: 0.35 * e(fr)
        c.face["blink_R"] = lambda fr: 0.38 * e(fr)
        c.face["mouth_open"] = lambda fr: 0.2 * (1 - e(fr))
    else:
        c.face["brow_up"] = lambda fr: 0.35 + 0.15 * e(fr)
        c.face["brow_down"] = lambda fr: 0.0
        c.face["cheek_puff"] = lambda fr: 0.2 + 0.4 * e(fr)
        c.face["mouth_open"] = lambda fr: 0.1
        c.face["smile"] = lambda fr: 0.05
    c.events += pulls
    c.extras.update(grip="rope", ropePerCycle=0.076, rope=dict(edge=(0, y_edge, 0), h=ROPE_H, back=back))
    c.extras["station"] = dict(kind="rope", edge=(0, y_edge, 0.0), h_at=lambda_rope_pts(H, y_edge))
    return c


def lambda_rope_pts(H, y_edge):
    return [(0, y, round(H(y), 4)) for y in (0.06, 0.0, -0.05, y_edge)]


def clip_rope_lower():
    return rope_clip("rope_lower", "lower", 0)


def clip_rope_haul():
    return rope_clip("rope_haul", "haul", 0)


def clip_rope_lower_b():
    return rope_clip("rope_lower_b", "lower", 1)


def clip_rope_haul_b():
    return rope_clip("rope_haul_b", "haul", 1)


# =================================================================================
# LOOKOUT (loop) — up on tiptoe at the rainy window, paws flat on the glass, nose almost
# touching. Breathes on the glass (fog), follows the city lights: a slow drift right, a
# perk at something (a train on the bridge), follows it left on tiptoe with the paws sliding
# along the glass, wipes the fog with a little circular rub, settles back with a contented
# sigh. Moving hold throughout: the paws stay planted on the glass while the body sways.
# =================================================================================
def clip_lookout():
    N = 330
    c = Clip("lookout", N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    G = -GLASS  # glass plane (root y)
    # paw contact points on the glass (x, z); they slide during the follow
    pawL = [(0, (0.024, 0.100), EASE), (130, (0.024, 0.100), EASE), (150, (0.030, 0.106), EASE), (196, (0.016, 0.108), EASE), (226, (0.020, 0.102), EASE), (240, (0.024, 0.100), EASE)]
    pawR = [(0, (-0.022, 0.096), EASE), (128, (-0.022, 0.096), EASE), (148, (-0.018, 0.103), EASE), (194, (-0.032, 0.106), EASE), (224, (-0.026, 0.100), EASE),
            (236, (-0.026, 0.100), EASE), (244, (-0.014, 0.116), EASE), (250, (-0.020, 0.124), "auto"), (256, (-0.008, 0.122), "auto"), (262, (-0.014, 0.114), "auto"), (268, (-0.006, 0.120), "auto"), (276, (-0.018, 0.112), EASE), (290, (-0.022, 0.096), EASE)]
    cL, cR = Curve(pawL, N), Curve(pawR, N)
    offR = Curve([(0, 0.0), (238, 0.0, EASE), (244, 1.0, EASE), (272, 1.0, EASE), (282, 0.0, EASE)], N)  # R paw off the glass? (no: wipe = still on)
    c.fn("arm.L", lambda fr: W_of("L", (cL(fr)[0], G + 0.010, cL(fr)[1])))
    c.fn("arm.R", lambda fr: W_of("R", (cR(fr)[0], G + 0.010 + 0.0015 * offR(fr), cR(fr)[1])))
    c.poses([(0, {"hand.L": (0, -80, -90), "hand.R": ME((0, -80, -90)), "elbow.L": (1, 0.2, -0.8), "elbow.R": (-1, 0.2, -0.8), "curl.L": (8, 6, 10, 14), "curl.R": (8, 6, 10, 14), "spread.L": 10, "spread.R": 10})])
    c.poses([(0, {"curl.R": (8, 6, 10, 14)}), (240, {"curl.R": (8, 6, 10, 14)}), (246, {"curl.R": (30, 35, 40, 45)}), (276, {"curl.R": (30, 35, 40, 45)}), (284, {"curl.R": (8, 6, 10, 14)})])
    # body: tiptoe stretch toward the glass; head yaw follows lights; tiptoe on the follow
    yaw = Curve([(0, 4.0, EASE), (40, -6.0, EASE), (80, -12.0, EASE), (112, -10.0, EASE), (124, -14.0, EASE),
                 (132, 16.0, FAST), (140, 20.0, EASE), (170, 6.0, "auto"), (200, -18.0, "auto"), (226, -24.0, EASE), (240, -10.0, EASE), (250, 2.0, EASE), (290, 6.0, EASE), (330, 4.0, EASE)], N)
    pitch = Curve([(0, 6.0, EASE), (60, 8.0, EASE), (124, 4.0, EASE), (134, 12.0, FAST), (170, 10.0, EASE), (226, 8.0, EASE), (246, -6.0, EASE), (276, -4.0, EASE), (300, 4.0, EASE), (330, 6.0, EASE)], N)
    toe = Curve([(0, 0.0, EASE), (128, 0.0, EASE), (138, 1.0, FAST), (215, 1.0, EASE), (236, 0.0, EASE), (330, 0.0)], N)
    breath = Curve([(0, 0.0, EASE), (24, 1.0, EASE), (60, 0.0, EASE), (84, 1.0, EASE), (118, 0.0, EASE), (290, 0.0, EASE), (300, 1.3, EASE), (322, 0.0, EASE)], N)
    sigh = Curve([(0, 0.0), (286, 0.0, EASE), (300, 1.0, EASE), (318, 0.0, EASE), (329, 0.0)], N)
    c.fn("hips.loc", lambda fr: (0.0012 * math.sin(math.radians(yaw(fr)) * 3), -0.004 - 0.004 * toe(fr), CROUCH + 0.002 + 0.008 * toe(fr) + 0.0006 * breath(fr) - 0.002 * sigh(fr)))
    c.fn("hips", lambda fr: (10 - 2 * toe(fr), 0.12 * yaw(fr), 0.15 * yaw(fr)))
    c.fn("spine_01", lambda fr: (3 - 1.5 * breath(fr), 0, 0.12 * yaw(fr)))
    c.fn("spine_02", lambda fr: (2 - 1.5 * breath(fr), 0, 0.12 * yaw(fr)))
    c.fn("chest", lambda fr: (0 - 3 * breath(fr) + 4 * sigh(fr), 0, 0.15 * yaw(fr)))
    c.fn("neck", lambda fr: (-pitch(fr) * 0.4, 0, yaw(fr) * 0.35))
    c.fn("head", lambda fr: (-pitch(fr) * 0.6 - 4 + 6 * sigh(fr), -yaw(fr) * 0.15, yaw(fr) * 0.55))
    c.lags.update({"neck": 2, "head": 3, "chest": 1.5})
    c.fn("foot.L", lambda fr: (0.004, 0.006, 0, 12, 4 + 22 * toe(fr), -10 * toe(fr)))
    c.fn("foot.R", lambda fr: MF((0.004, -0.002, 0, 14, 4 + 20 * toe(fr), -10 * toe(fr))))
    c.lags.update({"foot.L": 2, "foot.R": 3})
    # tail curled around the feet, the tip flicking with interest on the perk
    tflick = Curve([(0, 0.0), (128, 0.0, EASE), (134, 1.0, FAST), (142, -0.6), (152, 0.8), (165, 0.0, EASE), (329, 0.0)], N)
    c.fn("tail", lambda fr: (-6, 30, 6, 70, 10 + 30 * tflick(fr), 60 + 40 * tflick(fr)))
    c.tail_lag = 3
    ears(c, [(0, (-6, 6), (-6, -6), EASE), (100, (-4, 5), (-8, -6), EASE), (130, (-4, 5), (-8, -6), EASE), (134, (18, -4), (20, 4), FAST), (160, (12, -2), (14, 2), EASE), (240, (6, 0), (6, 0), EASE), (300, (-10, 8), (-10, -8), EASE)])
    whisk(c, [122, 136, 138.5, 210], 10)
    c.fn("jaw", lambda fr: (3 * breath(fr) * (1 if fr % N < 130 else 0) + 4 * sigh(fr), 0, 0))
    c.face["mouth_open"] = lambda fr: 0.2 * breath(fr) * (1 if fr % N < 130 or fr % N > 285 else 0) + 0.2 * sigh(fr)
    c.face["smile"] = lambda fr: 0.25 + 0.3 * toe(fr) + 0.35 * sigh(fr)
    c.face["brow_up"] = lambda fr: 0.15 + 0.6 * toe(fr) * max(0, 1 - abs((fr % N) - 150) / 60)
    c.face["sniff"] = lambda fr: 0.0
    c.poses([(0, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (286, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (300, {"face.blink_L": 0.7, "face.blink_R": 0.7}), (316, {"face.blink_L": 0.0, "face.blink_R": 0.0})])
    c.extras["noBlink"] = [[288 / FPS, 318 / FPS]]
    c.events += [(30, "fog", {}), (90, "fog", {}), (134, "perk", {}), (250, "wipe", {}), (300, "fog", {})]
    c.extras["station"] = dict(kind="glass", y=G)
    return c


# =================================================================================
# SLEEP (loop) — curled belly-down in the folded towel, the body bent into a C (head
# around toward the hip), chin resting on the folded paws, the tail wrapped around the front.
# Slow breaths (belly), an ear twitch, a dream: whiskers + paws twitch, a little chew, then a
# hind-foot kick, a sigh, settle.
# =================================================================================
# lying belly-down: the hips pitch the trunk forward ~68°, so a plan-view curl is a side-bend
# (+y) of each spine bone (a z-turn would roll the trunk about its own axis)
SLEEP_BASE = {"hips.loc": (0.002, 0.014, -0.027), "hips": (68, 0, 8), "spine_01": (4, 12, 0), "spine_02": (3, 14, 0), "chest": (2, 14, 0), "neck": (-26, 18, 4), "head": (-22, 22, 14)}
SLEEP_TAIL = (-58, 46, 0, 150, 6, 70)   # base pitch cancels the hips pitch; wraps round the front


def sleep_pose_feet():
    return {"foot.L": (0.010, -0.022, 0.0, 30, -6, 4), "foot.R": MF((0.006, -0.016, 0.0, 26, -8, 4)), "knee.L": (1.0, -0.8, 0.5), "knee.R": (-1.0, -0.8, 0.5)}


def clip_sleep():
    N = 300
    c = Clip("sleep", N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    br = Curve([(0, 0.0, EASE), (30, 1.0, EASE), (80, 0.0, EASE), (108, 0.9, EASE), (160, 0.0, EASE), (190, 1.1, EASE), (232, 0.0, EASE), (262, 1.0, EASE), (299, 0.0, EASE)], N)
    dream = Curve([(0, 0.0), (180, 0.0, EASE), (186, 1.0, EASE), (214, 1.0, EASE), (222, 0.0, EASE), (299, 0.0)], N)
    kick = Curve([(0, 0.0), (202, 0.0), (205, 1.0, FAST), (208, 0.1), (211, 0.8, FAST), (216, 0.0, EASE), (299, 0.0)], N)
    b = SLEEP_BASE
    c.fn("hips.loc", lambda fr: (b["hips.loc"][0], b["hips.loc"][1], b["hips.loc"][2] + 0.0012 * br(fr)))
    c.fn("hips", lambda fr: (b["hips"][0] - 1.5 * br(fr), b["hips"][1], b["hips"][2]))
    c.fn("spine_01", lambda fr: (b["spine_01"][0] - 2 * br(fr), b["spine_01"][1], b["spine_01"][2]))
    c.fn("spine_02", lambda fr: (b["spine_02"][0] - 2 * br(fr), b["spine_02"][1], b["spine_02"][2]))
    c.fn("chest", lambda fr: (b["chest"][0] - 2 * br(fr), b["chest"][1], b["chest"][2]))
    c.fn("neck", lambda fr: (b["neck"][0] + 1 * br(fr), b["neck"][1], b["neck"][2]))
    c.fn("head", lambda fr: (b["head"][0] + 2 * br(fr) + 2 * dream(fr), b["head"][1], b["head"][2] - 2 * dream(fr)))
    c.lags.update({"head": 4, "neck": 3})
    # paws folded under the chin (root space), twitching in the dream
    pw = lambda side, base: (lambda fr: W_of(side, (base[0] + (0.002 if side == "L" else -0.002) * dream(fr) * math.sin(fr * 1.7), base[1], base[2] + 0.003 * dream(fr) * max(0, math.sin(fr * 2.3)))))
    c.fn("arm.L", pw("L", (0.014, -0.046, 0.010)))
    c.fn("arm.R", pw("R", (-0.008, -0.050, 0.008)))
    c.poses([(0, {"hand.L": (60, 60, -130), "hand.R": ME((70, 50, -100)), "elbow.L": (1, 0.2, -1), "elbow.R": (-1, 0.2, -1)})])
    c.fn("curl.L", lambda fr: (40 + 25 * dream(fr) * max(0, math.sin(fr * 1.9)), 45, 50, 55))
    c.fn("curl.R", lambda fr: (45, 50 + 25 * dream(fr) * max(0, math.sin(fr * 2.1 + 1)), 55, 60))
    f0 = sleep_pose_feet()
    c.poses([(0, {"knee.L": f0["knee.L"], "knee.R": f0["knee.R"]})])
    fL, fR = f0["foot.L"], f0["foot.R"]
    c.fn("foot.L", lambda fr: (fL[0], fL[1] - 0.012 * kick(fr), fL[2] + 0.004 * kick(fr), fL[3], fL[4] - 20 * kick(fr), 10 * kick(fr)))
    c.fn("foot.R", lambda fr: fR)
    T = SLEEP_TAIL
    c.fn("tail", lambda fr: (T[0], T[1], T[2], T[3], T[4], T[5] + 14 * dream(fr) * math.sin(fr * 0.9)))
    c.tail_lag = 4
    ears(c, [(0, (-24, 14), (-22, -14), EASE), (60, (-24, 14), (-22, -14)), (62, (-36, 22), (-22, -14), FAST), (65, (-18, 10), (-22, -14), FAST), (70, (-24, 14), (-22, -14), EASE),
             (186, (-20, 12), (-18, -12), EASE), (214, (-28, 14), (-26, -14), EASE), (270, (-24, 14), (-22, -14))])
    whisk(c, [188, 192, 197, 200], 8)
    c.fn("jaw", lambda fr: (4 * dream(fr) * max(0, math.sin(fr * 1.2)), 0, 0))
    c.face["blink_L"] = lambda fr: 1.0
    c.face["blink_R"] = lambda fr: 1.0
    c.face["smile"] = lambda fr: 0.35 + 0.25 * dream(fr) - 0.1 * kick(fr)
    c.face["brow_up"] = lambda fr: 0.1 * br(fr) + 0.3 * dream(fr)
    c.face["mouth_open"] = lambda fr: 0.04 + 0.05 * br(fr)
    c.face["cheek_puff"] = lambda fr: 0.25 * dream(fr) * max(0, math.sin(fr * 1.2))
    c.extras["noBlink"] = [[0, N / FPS]]
    c.extras.update(noPlant=True, seated=True)
    c.events += [(62, "ear_twitch", {}), (205, "kick", {})]
    c.extras["station"] = dict(kind="towel", size=(0.11, 0.012, 0.09))
    return c


# =================================================================================
# WAKE (one-shot) — from the sleep pose: an ear flick, eyes flutter, lift the head, push up
# on the paws onto the haunches, a huge stretch (arms up, back arched, tiptoe toes curled,
# tail straight) into a big yawn with eyes squeezed, rub the eyes with both fists (head
# ducking into the paws), a shake of the head, blink blink, stand up and a little smile.
# Ends in STAND so it hands off to walk/idle.
# =================================================================================
def clip_wake():
    N = 180
    c = Clip("wake", N, loop=False)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    b = SLEEP_BASE
    SIT = {"hips.loc": (0.0, 0.012, -0.024), "hips": (-6, 0, 0), "spine_01": (10, 0, 0), "spine_02": (8, 0, 0), "chest": (6, 0, 0), "neck": (-6, 0, 0), "head": (-2, 0, 0)}
    STRETCH = {"hips.loc": (0.0, 0.010, -0.014), "hips": (-10, 0, 0), "spine_01": (-3, 0, 0), "spine_02": (-3, 0, 0), "chest": (-6, 0, 0), "neck": (2, 0, 0), "head": (-6, 0, 0)}
    RUB = {"hips.loc": (0.0, 0.012, -0.022), "hips": (-4, 0, 0), "spine_01": (12, 0, 0), "spine_02": (10, 0, 0), "chest": (10, 0, 0), "neck": (8, 0, 0), "head": (24, 0, 0)}
    c.poses([
        (0, dict(b), EASE),
        (14, dict(b), EASE),
        (24, dict(b, **{"neck": (-34, 10, 2), "head": (-26, 10, 4)}), EASE),                # head up, groggy, uncurling
        (34, {"hips.loc": (0.002, 0.016, -0.025), "hips": (44, 0, 4), "spine_01": (6, 4, 0), "spine_02": (5, 4, 0), "chest": (4, 4, 0), "neck": (-18, 4, 0), "head": (-14, 4, 2)}, EASE),
        (46, SIT, EASE),                                                                    # on the haunches
        (54, dict(SIT, **{"hips.loc": (0.0, 0.012, -0.026), "chest": (10, 0, 0), "head": (6, 0, 0)}), EASE),  # anticipation
        (68, STRETCH, EASE),
        (84, dict(STRETCH, **{"chest": (-7, 2, 0), "head": (-10, 3, 4)}), EASE),            # yawn peak
        (94, dict(SIT, **{"head": (4, 0, 0)}), EASE),
        (100, RUB, EASE),
        (108, dict(RUB, **{"head": (26, 4, -6)}), "auto"),
        (116, dict(RUB, **{"head": (26, -4, 6)}), "auto"),
        (122, RUB, EASE),
        (128, dict(SIT, **{"head": (-4, 0, 14)}), FAST),                                    # head shake
        (131, dict(SIT, **{"head": (-4, 0, -14)}), FAST),
        (134, dict(SIT, **{"head": (-4, 0, 8)}), FAST),
        (138, dict(SIT, **{"head": (-4, 0, 0)}), EASE),
        (146, dict(SIT, **{"hips.loc": (0.0, 0.010, -0.028), "hips": (16, 0, 0), "head": (-8, 0, 0)}), EASE),  # lean to rise
        (160, dict(STAND, **{"hips.loc": (0.0, 0.002, CROUCH + 0.002), "chest": (-3, 0, 0)}), FAST),
        (172, STAND, EASE),
        (180, STAND, EASE),
    ])
    c.lags.update({"head": 1.5, "neck": 1, "chest": 0.5})
    fS = sleep_pose_feet()
    sitF = {"foot.L": (0.006, -0.010, 0, 20, -4, 4), "foot.R": MF((0.006, -0.008, 0, 22, -4, 4)), "knee.L": (0.6, -1, 0.4), "knee.R": (-0.6, -1, 0.4)}
    tipF = {"foot.L": (0.006, -0.010, 0, 20, 4, -12), "foot.R": MF((0.006, -0.008, 0, 22, 4, -12))}
    c.poses([(0, fS, EASE), (30, fS, EASE), (46, sitF, EASE), (60, sitF, EASE), (72, tipF, EASE), (86, tipF, EASE), (96, sitF, EASE), (146, sitF, EASE), (160, dict(FEET, **{"knee.L": (0.15, -1, 0.15), "knee.R": (-0.15, -1, 0.15)}), EASE), (180, FEET, EASE)])
    # arms: paws under chin -> push on the towel -> on the knees -> stretch up -> fists to eyes
    WL, WR = (lambda p: W_of("L", p)), (lambda p: W_of("R", p))
    c.poses([
        (0, {"arm.L": WL((0.014, -0.046, 0.010)), "arm.R": WR((-0.008, -0.050, 0.008)), "hand.L": (60, 60, -130), "hand.R": ME((70, 50, -100))}, EASE),
        (26, {"arm.L": WL((0.020, -0.044, 0.006)), "arm.R": WR((-0.020, -0.044, 0.006)), "hand.L": (0, 0, -90), "hand.R": ME((0, 0, -90))}, EASE),   # palms on the towel
        (36, {"arm.L": WL((0.022, -0.040, 0.004)), "arm.R": WR((-0.022, -0.040, 0.004))}, EASE),   # push up
        (48, {"arm.L": WL((0.026, -0.030, 0.050)), "arm.R": WR((-0.026, -0.030, 0.050)), "hand.L": (0, 60, -60), "hand.R": ME((0, 60, -60))}, EASE),
        (56, {"arm.L": WL((0.022, -0.026, 0.060)), "arm.R": WR((-0.022, -0.026, 0.060))}, EASE),
        (70, {"arm.L": WL((0.030, -0.004, 0.138)), "arm.R": WR((-0.030, -0.004, 0.138)), "hand.L": (0, -80, 0), "hand.R": ME((0, -80, 0))}, EASE),  # arms up!
        (84, {"arm.L": WL((0.034, 0.002, 0.140)), "arm.R": WR((-0.034, 0.002, 0.140))}, EASE),
        (96, {"arm.L": WL((0.020, -0.030, 0.090)), "arm.R": WR((-0.020, -0.030, 0.090)), "hand.L": (-60, 0, -100), "hand.R": ME((-60, 0, -100))}, EASE),
        (102, {"arm.L": WL((0.014, -0.036, 0.112)), "arm.R": WR((-0.014, -0.036, 0.112)), "hand.L": (-80, 0, -150), "hand.R": ME((-80, 0, -150))}, EASE),  # fists at eyes
        (106, {"arm.L": WL((0.016, -0.034, 0.114))}, "auto"), (110, {"arm.L": WL((0.012, -0.038, 0.110)), "arm.R": WR((-0.016, -0.034, 0.114))}, "auto"),
        (114, {"arm.L": WL((0.016, -0.034, 0.114)), "arm.R": WR((-0.012, -0.038, 0.110))}, "auto"), (118, {"arm.L": WL((0.012, -0.038, 0.110)), "arm.R": WR((-0.016, -0.034, 0.114))}, "auto"),
        (124, {"arm.L": WL((0.014, -0.036, 0.112)), "arm.R": WR((-0.014, -0.036, 0.112))}, EASE),
        (134, {"arm.L": WL((0.032, -0.020, 0.060)), "arm.R": WR((-0.032, -0.020, 0.060)), "hand.L": (0, 70, -40), "hand.R": ME((0, 70, -40))}, EASE),
        (160, {"arm.L": W_of("L", add((0.0545, 0.002, 0.095), ARM_HANG)), "arm.R": W_of("R", add((-0.0545, 0.002, 0.095), MX(ARM_HANG))), "hand.L": HAND_HANG, "hand.R": ME(HAND_HANG)}, EASE),
        (180, {"arm.L": W_of("L", add((0.0545, 0.002, 0.095), ARM_HANG)), "arm.R": W_of("R", add((-0.0545, 0.002, 0.095), MX(ARM_HANG)))}, EASE),
    ])
    c.poses([(0, {"elbow.L": (1, 0.2, -1), "elbow.R": (-1, 0.2, -1)}), (60, {"elbow.L": (1, 0.3, -0.5), "elbow.R": (-1, 0.3, -0.5)}), (70, {"elbow.L": (1, 0.2, 0.3), "elbow.R": (-1, 0.2, 0.3)}), (96, {"elbow.L": (1, -0.2, -0.6), "elbow.R": (-1, -0.2, -0.6)}), (160, {"elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)})])
    c.poses([(0, {"curl.L": (40, 45, 50, 55), "curl.R": (45, 50, 55, 60)}), (26, {"curl.L": (10, 10, 15, 20), "curl.R": (10, 10, 15, 20)}), (64, {"curl.L": (0, 0, 0, 0), "curl.R": (0, 0, 0, 0), "spread.L": 0, "spread.R": 0}),
             (78, {"curl.L": (-10, -10, -10, -10), "curl.R": (-10, -10, -10, -10), "spread.L": 25, "spread.R": 25}), (94, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75), "spread.L": 0, "spread.R": 0}),
             (102, {"curl.L": (80, 85, 90, 90), "curl.R": (80, 85, 90, 90)}), (130, {"curl.L": (40, 45, 50, 55), "curl.R": (40, 45, 50, 55)})])
    c.poses([(0, {"tail": SLEEP_TAIL}, EASE), (24, {"tail": SLEEP_TAIL}, EASE), (34, {"tail": (-30, 30, 4, 90, 6, 50)}, EASE), (50, {"tail": (-10, 20, 8, 50, 8, 40)}, EASE), (72, {"tail": (6, 0, 4, 0, 0, 0)}, EASE), (86, {"tail": (8, 4, 4, 8, 0, 10)}, EASE), (110, {"tail": (-8, 10, 8, 20, 10, 30)}, EASE), (180, {"tail": (-6, 6, 10, 10, 10, 20)}, EASE)])
    c.tail_lag = 3
    ears(c, [(0, (-24, 14), (-22, -14), EASE), (8, (-24, 14), (-22, -14)), (10, (-6, 4), (-22, -14), FAST), (13, (-20, 12), (-22, -14), FAST), (24, (-10, 6), (-12, -6), EASE),
             (70, (-30, 16), (-30, -16), EASE), (88, (-30, 16), (-30, -16), EASE), (98, (0, 0), (0, 0), EASE), (128, (8, -4), (-8, 4), FAST), (131, (-8, 4), (8, -4), FAST), (136, (6, 0), (6, 0), EASE), (180, (0, 0), (0, 0), EASE)], lagL=1, lagR=1.5)
    c.poses([(0, {"jaw": (0, 0, 0)}), (70, {"jaw": (2, 0, 0)}), (80, {"jaw": (16, 0, 0)}, EASE), (88, {"jaw": (14, 0, 0)}), (94, {"jaw": (0, 0, 0)}, FAST), (180, {"jaw": (0, 0, 0)})])
    whisk(c, [20, 140], 9)
    c.poses([
        (0, {"face.blink_L": 1.0, "face.blink_R": 1.0, "face.smile": 0.35, "face.mouth_open": 0.04, "face.brow_up": 0.0, "face.brow_down": 0.0}),
        (16, {"face.blink_L": 1.0, "face.blink_R": 1.0}), (18, {"face.blink_L": 0.6, "face.blink_R": 0.7}, FAST), (20, {"face.blink_L": 1.0, "face.blink_R": 1.0}),
        (24, {"face.blink_L": 0.55, "face.blink_R": 0.6, "face.brow_down": 0.3, "face.smile": 0.0}, EASE),
        (44, {"face.blink_L": 0.5, "face.blink_R": 0.5}),
        (66, {"face.blink_L": 0.8, "face.blink_R": 0.8, "face.brow_up": 0.3, "face.brow_down": 0.0, "face.mouth_open": 0.1}),
        (80, {"face.blink_L": 1.0, "face.blink_R": 1.0, "face.mouth_open": 1.0, "face.brow_up": 0.8}, EASE),
        (88, {"face.mouth_open": 0.95}),
        (94, {"face.mouth_open": 0.05, "face.brow_up": 0.2, "face.cheek_puff": 0.3}, FAST),
        (100, {"face.cheek_puff": 0.0, "face.blink_L": 1.0, "face.blink_R": 1.0}),
        (124, {"face.blink_L": 1.0, "face.blink_R": 1.0, "face.brow_down": 0.2}),
        (130, {"face.blink_L": 0.2, "face.blink_R": 0.2, "face.brow_down": 0.0}, EASE),
        (138, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.brow_up": 0.5}),
        (141, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST), (144, {"face.blink_L": 0.0, "face.blink_R": 0.0}, FAST),
        (147, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST), (150, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.3}, FAST),
        (170, {"face.smile": 0.75, "face.brow_up": 0.4}),
        (180, {"face.smile": 0.5, "face.brow_up": 0.2}),
    ])
    c.extras["noBlink"] = [[0, 152 / FPS]]
    c.events += [(36, "push", {}), (80, "yawn", {}), (160, "stand", {})]
    c.extras["station"] = dict(kind="towel", size=(0.11, 0.012, 0.09))
    return c


# =================================================================================
# EAT (loops, three variations so 22 rats don't twin). Seated on the haunches beside the
# bowl, feet out in front, tail curled.
#   eat:   reach into the bowl, pinch up a strand, lift it high (the strand trailing), tip
#          the head back and slurp it up hand over hand, chew with puffed cheeks, happy eyes.
#   eat_b: squirrel-style: holds a little bundle of noodles in both paws at the chin and
#          nibbles fast, pauses to look round happily (at a neighbour), nibbles again.
#   eat_c: the greedy one: two-handed scoop from the bowl to the mouth, big chew, licks the
#          fingers one by one, pats the belly, leans in for more.
# =================================================================================
def eat_base(c, d=None):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    c.extras.update(seated=True, noPlant=True, bowlDist=d or EAT_D)
    c.extras["station"] = dict(kind="bowl", center=(0, -(d or EAT_D), 0), r=BOWL_R, h=BOWL_H, sit=True)


SEAT = {"hips.loc": (0.0, 0.010, EAT_SIT), "hips": (-12, 0, 0), "spine_01": (10, 0, 0), "spine_02": (8, 0, 0), "chest": (4, 0, 0), "neck": (-4, 0, 0), "head": (2, 0, 0)}
SEAT_FEET = {"foot.L": (0.008, -0.018, 0, 22, -10, 6), "foot.R": MF((0.008, -0.014, 0, 26, -8, 4)), "knee.L": (0.7, -1, 0.5), "knee.R": (-0.7, -1, 0.5)}
MOUTH = (0.0, -0.050, 0.112)   # root-space point just under the muzzle when the head bows a little


def clip_eat():
    N = 120
    c = Clip("eat", N)
    eat_base(c)
    inbowl = (0.004, -(EAT_D - BOWL_R) - 0.018, BOWL_H - 0.012)
    WL, WR = (lambda p: W_of("L", p)), (lambda p: W_of("R", p))
    c.poses([
        (0, dict(SEAT, **{"head": (6, 0, 0)}), EASE),
        (10, {"hips": (-2, 0, 0), "spine_01": (16, 0, 0), "spine_02": (12, 0, 0), "chest": (10, 0, -6), "neck": (-10, 0, 0), "head": (-6, 0, -4)}, EASE),   # lean in to the bowl
        (18, {"hips": (0, 0, 0), "spine_01": (18, 0, 0), "chest": (12, 0, -8), "head": (-10, -2, -6)}, EASE),
        (26, {"hips": (-10, 0, 0), "spine_01": (10, 0, 0), "spine_02": (8, 0, 0), "chest": (2, 0, 0), "neck": (-8, 0, 0), "head": (-18, 0, 0)}, EASE),   # lift: look up at the strand
        (34, {"hips": (-14, 0, 0), "chest": (-2, 0, 0), "neck": (-10, 0, 0), "head": (-26, 2, 4)}, EASE),   # head back, slurp
        (40, {"head": (-20, 2, 2)}, "auto"), (46, {"head": (-14, 2, 0)}, "auto"), (52, {"head": (-6, 0, 0), "neck": (-4, 0, 0)}, EASE),
        (60, dict(SEAT, **{"head": (4, 4, 6)}), EASE),       # chew
        (66, {"head": (6, 3, 4)}, "auto"), (72, {"head": (3, 4, 6)}, "auto"), (78, {"head": (6, 2, 2)}, "auto"),
        (88, dict(SEAT, **{"chest": (2, 2, 10), "neck": (-4, 0, 8), "head": (0, 6, 16)}), EASE),   # happy glance to the neighbour
        (104, dict(SEAT, **{"chest": (2, 2, 8), "neck": (-4, 0, 6), "head": (2, 6, 14)}), EASE),
        (120, dict(SEAT, **{"head": (6, 0, 0)}), EASE),
    ])
    c.lags.update({"head": 1.5, "neck": 1, "chest": 0.5})
    c.poses([
        (0, {"arm.L": WL((0.022, -0.030, 0.062)), "arm.R": WR((-0.024, -0.034, 0.066)), "hand.L": (0, 60, -60), "hand.R": ME((0, 50, -70))}, EASE),
        (12, {"arm.R": WR((-0.010, inbowl[1] + 0.006, BOWL_H + 0.014)), "hand.R": ME((40, 40, -90))}, EASE),
        (18, {"arm.R": WR(inbowl), "hand.R": ME((70, 40, -90))}, EASE),       # pinch the strand
        (20, {"arm.R": WR(add(inbowl, (0, 0, 0.002)))}, "auto"),
        (28, {"arm.R": WR((-0.014, -0.040, 0.120)), "hand.R": ME((-40, 0, -90)), "arm.L": WL((0.012, -0.040, 0.104)), "hand.L": (-30, 0, -90)}, FAST),   # lift high, other hand meets
        (34, {"arm.R": WR((-0.010, -0.040, 0.126)), "arm.L": WL((0.006, -0.044, 0.110))}, EASE),
        (40, {"arm.R": WR((-0.004, -0.044, 0.112)), "arm.L": WL((0.010, -0.040, 0.124))}, "auto"),   # hand over hand: feeding the strand in
        (46, {"arm.R": WR((-0.010, -0.040, 0.124)), "arm.L": WL((0.004, -0.046, 0.110))}, "auto"),
        (52, {"arm.R": WR((-0.006, -0.046, 0.110)), "arm.L": WL((0.008, -0.044, 0.112))}, EASE),
        (60, {"arm.L": WL((0.020, -0.034, 0.072)), "arm.R": WR((-0.020, -0.036, 0.074)), "hand.L": (0, 50, -70), "hand.R": ME((0, 50, -70))}, EASE),
        (90, {"arm.L": WL((0.022, -0.030, 0.064)), "arm.R": WR((-0.024, -0.034, 0.066))}, EASE),
        (120, {"arm.L": WL((0.022, -0.030, 0.062)), "arm.R": WR((-0.024, -0.034, 0.066)), "hand.L": (0, 60, -60), "hand.R": ME((0, 50, -70))}, EASE),
    ])
    c.poses([(0, {"elbow.L": (1, 0.3, -0.7), "elbow.R": (-1, 0.3, -0.7)}), (28, {"elbow.L": (1, 0.0, -0.6), "elbow.R": (-1, 0.0, -0.6)}), (60, {"elbow.L": (1, 0.3, -0.7), "elbow.R": (-1, 0.3, -0.7)})])
    c.poses([(0, {"curl.L": (40, 45, 50, 55), "curl.R": (40, 45, 50, 55)}), (16, {"curl.R": (5, 30, 40, 45)}), (19, {"curl.R": (60, 40, 55, 60)}, FAST), (28, {"curl.L": (60, 40, 55, 60)}), (54, {"curl.L": (60, 40, 55, 60), "curl.R": (60, 40, 55, 60)}), (60, {"curl.L": (40, 45, 50, 55), "curl.R": (40, 45, 50, 55)})])
    c.poses([(0, SEAT_FEET, EASE), (88, {"foot.L": (0.008, -0.022, 0, 22, -16, 10)}, EASE), (100, {"foot.L": (0.008, -0.018, 0, 22, -10, 6)}, EASE)])
    c.poses([(0, {"tail": (24, 24, 10, 50, 10, 50)}, EASE), (60, {"tail": (24, 30, 10, 60, 10, 60)}, EASE)])
    c.tail_lag = 4
    c.poses([(0, {"jaw": (0, 0, 0)}), (34, {"jaw": (6, 0, 0)}), (52, {"jaw": (2, 0, 0)}), (60, {"jaw": (0, 0, 0)}), (63, {"jaw": (6, 0, 0)}), (66, {"jaw": (1, 0, 0)}), (69, {"jaw": (6, 0, 0)}), (72, {"jaw": (1, 0, 0)}), (75, {"jaw": (6, 0, 0)}), (78, {"jaw": (1, 0, 0)}), (82, {"jaw": (0, 0, 0)})])
    ears(c, [(0, (0, 4), (0, -4), EASE), (34, (-10, 6), (-10, -6), EASE), (60, (6, 2), (6, -2), EASE), (88, (10, -2), (4, 2), EASE), (120, (0, 4), (0, -4), EASE)])
    c.poses([
        (0, {"face.smile": 0.55, "face.mouth_open": 0.0, "face.cheek_puff": 0.0, "face.brow_up": 0.2, "face.blink_L": 0, "face.blink_R": 0}),
        (18, {"face.mouth_open": 0.3, "face.smile": 0.4}),
        (34, {"face.mouth_open": 0.45, "face.cheek_puff": 0.2, "face.brow_up": 0.5}),
        (52, {"face.mouth_open": 0.05, "face.cheek_puff": 0.6, "face.smile": 0.5}),
        (62, {"face.cheek_puff": 0.7, "face.blink_L": 0.75, "face.blink_R": 0.75, "face.smile": 0.9}),
        (80, {"face.cheek_puff": 0.3, "face.blink_L": 0.7, "face.blink_R": 0.7}),
        (88, {"face.cheek_puff": 0.0, "face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 1.0, "face.brow_up": 0.5}),
        (106, {"face.smile": 0.7, "face.brow_up": 0.3}),
        (120, {"face.smile": 0.55, "face.brow_up": 0.2}),
    ])
    c.extras["noBlink"] = [[58 / FPS, 86 / FPS]]
    c.events += [(19, "pinch", {"hand": "R"}), (34, "slurp", {}), (63, "chew", {})]
    return c


def clip_eat_b():
    N = 132
    c = Clip("eat_b", N)
    eat_base(c, EAT_B_D)
    WL, WR = (lambda p: W_of("L", p)), (lambda p: W_of("R", p))
    chin = (0.0, -0.046, 0.100)
    nib = Curve([(0, 0.0), (6, 1.0), (9, 0.0), (12, 1.0), (15, 0.0), (18, 1.0), (21, 0.0), (24, 1.0), (27, 0.0), (30, 1.0), (33, 0.0), (36, 0.0), (66, 0.0), (72, 1.0), (75, 0.0), (78, 1.0), (81, 0.0), (84, 1.0), (87, 0.0), (90, 1.0), (93, 0.0), (131, 0.0)], N)
    look = Curve([(0, 0.0, EASE), (38, 0.0, EASE), (46, 1.0, EASE), (60, 1.0, EASE), (66, 0.0, EASE), (96, 0.0, EASE), (104, -0.8, EASE), (124, -0.8, EASE), (131.9, 0.0, EASE)], N)
    c.fn("hips.loc", lambda fr: (0.0, 0.010, EAT_SIT + 0.0005 * nib(fr)))
    c.fn("hips", lambda fr: (-14, 0, 2 * look(fr)))
    c.fn("spine_01", lambda fr: (10, 0, 2 * look(fr)))
    c.fn("spine_02", lambda fr: (9, 0, 2 * look(fr)))
    c.fn("chest", lambda fr: (8 - 2 * abs(look(fr)), 0, 6 * look(fr)))
    c.fn("neck", lambda fr: (2 - 6 * abs(look(fr)), 0, 10 * look(fr)))
    c.fn("head", lambda fr: (12 + 3 * nib(fr) - 12 * abs(look(fr)), 6 * look(fr), 22 * look(fr)))
    c.lags.update({"head": 1, "neck": 1.5, "chest": 2.5})
    hold = lambda fr: (1 - 0.5 * abs(look(fr)))
    c.fn("arm.L", lambda fr: WL((chin[0] + 0.008, chin[1] + 0.004 * (1 - hold(fr)), chin[2] - 0.016 * (1 - hold(fr)) + 0.002 * nib(fr))))
    c.fn("arm.R", lambda fr: WR((chin[0] - 0.008, chin[1] + 0.004 * (1 - hold(fr)), chin[2] - 0.016 * (1 - hold(fr)) + 0.002 * nib(fr))))
    c.poses([(0, {"hand.L": (-70, 0, -150), "hand.R": ME((-70, 0, -150)), "elbow.L": (1, 0.0, -0.8), "elbow.R": (-1, 0.0, -0.8), "curl.L": (55, 60, 65, 70), "curl.R": (55, 60, 65, 70)})])
    c.poses([(0, SEAT_FEET, EASE), (46, {"foot.R": MF((0.008, -0.016, 0, 26, -16, 10))}, EASE), (60, {"foot.R": MF((0.008, -0.014, 0, 26, -8, 4))}, EASE)])
    c.fn("tail", lambda fr: (24, 28 - 6 * look(fr - 6), 10, 56 - 10 * look(fr - 6), 10, 56 - 20 * look(fr - 6)))
    c.tail_lag = 4
    c.fn("jaw", lambda fr: (5 * nib(fr), 0, 0))
    c.fn("nose", lambda fr: (-6 * nib(fr), 0, 0))
    c.fn("whiskers.L", lambda fr: (-8 * nib(fr), 0, 4 * nib(fr)))
    c.fn("whiskers.R", lambda fr: (-8 * nib(fr), 0, -4 * nib(fr)))
    ears(c, [(0, (-4, 4), (-4, -4), EASE), (40, (-4, 4), (-4, -4), EASE), (46, (12, -4), (8, 2), EASE), (66, (-4, 4), (-4, -4), EASE), (104, (8, 2), (12, -4), EASE), (126, (-4, 4), (-4, -4), EASE)])
    c.face["smile"] = lambda fr: 0.45 + 0.5 * abs(look(fr))
    c.face["cheek_puff"] = lambda fr: 0.35 + 0.3 * nib(fr) * (1 - abs(look(fr)))
    c.face["brow_up"] = lambda fr: 0.15 + 0.45 * abs(look(fr))
    c.face["blink_L"] = lambda fr: 0.55 * max(0.0, abs(look(fr)) - 0.4) / 0.6
    c.face["blink_R"] = lambda fr: 0.55 * max(0.0, abs(look(fr)) - 0.4) / 0.6
    c.face["mouth_open"] = lambda fr: 0.12 * nib(fr)
    c.events += [(6, "nibble", {}), (46, "glance", {}), (104, "glance", {})]
    return c


def clip_eat_c():
    N = 150
    c = Clip("eat_c", N)
    eat_base(c)
    WL, WR = (lambda p: W_of("L", p)), (lambda p: W_of("R", p))
    inb = -(EAT_D - BOWL_R) - 0.016
    c.poses([
        (0, SEAT, EASE),
        (10, {"hips": (4, 0, 0), "spine_01": (18, 0, 0), "spine_02": (14, 0, 0), "chest": (12, 0, 0), "neck": (-14, 0, 0), "head": (-12, 0, 0)}, EASE),   # dive in
        (16, {"hips": (6, 0, 0), "spine_01": (20, 0, 0), "chest": (14, 0, 0), "head": (-8, 0, 0)}, EASE),
        (26, {"hips": (-8, 0, 0), "spine_01": (10, 0, 0), "spine_02": (8, 0, 0), "chest": (6, 0, 0), "neck": (-2, 0, 0), "head": (14, 0, 0)}, FAST),   # scoop to mouth, head down into it
        (30, {"head": (18, 0, 0)}, EASE),
        (36, dict(SEAT, **{"head": (4, 0, 0), "chest": (-2, 0, 0)}), EASE),     # big chew
        (40, {"head": (8, 0, 3)}, "auto"), (44, {"head": (3, 0, -3)}, "auto"), (48, {"head": (8, 0, 3)}, "auto"), (52, {"head": (3, 0, -2)}, "auto"),
        (60, dict(SEAT, **{"head": (10, -6, -10), "chest": (6, 0, -6)}), EASE),  # lick the R fingers
        (82, dict(SEAT, **{"head": (10, 6, 10), "chest": (6, 0, 6)}), EASE),     # lick the L fingers
        (100, dict(SEAT, **{"hips": (-18, 0, 0), "chest": (-6, 0, 0), "head": (-6, 0, 0)}), EASE),  # lean back, pat belly
        (118, dict(SEAT, **{"hips": (-18, 0, 0), "chest": (-6, 0, 0), "head": (-4, 2, 4)}), EASE),
        (132, dict(SEAT, **{"head": (6, 0, 0)}), EASE),
        (150, SEAT, EASE),
    ])
    c.lags.update({"head": 1.5, "neck": 1, "chest": 0.5})
    scoop = (0.0, inb, BOWL_H - 0.014)
    c.poses([
        (0, {"arm.L": WL((0.022, -0.030, 0.062)), "arm.R": WR((-0.022, -0.030, 0.062)), "hand.L": (0, 60, -60), "hand.R": ME((0, 60, -60))}, EASE),
        (10, {"arm.L": WL((0.016, inb + 0.006, BOWL_H + 0.010)), "arm.R": WR((-0.016, inb + 0.006, BOWL_H + 0.010)), "hand.L": (40, 30, -120), "hand.R": ME((40, 30, -120))}, EASE),
        (16, {"arm.L": WL((0.008, inb, BOWL_H - 0.012)), "arm.R": WR((-0.008, inb, BOWL_H - 0.012)), "hand.L": (60, 30, -130), "hand.R": ME((60, 30, -130))}, EASE),
        (26, {"arm.L": WL((0.008, -0.044, 0.098)), "arm.R": WR((-0.008, -0.044, 0.098)), "hand.L": (-60, 20, -150), "hand.R": ME((-60, 20, -150))}, FAST),
        (32, {"arm.L": WL((0.008, -0.046, 0.102)), "arm.R": WR((-0.008, -0.046, 0.102))}, EASE),
        (40, {"arm.L": WL((0.020, -0.032, 0.070)), "arm.R": WR((-0.020, -0.032, 0.070)), "hand.L": (0, 50, -70), "hand.R": ME((0, 50, -70))}, EASE),
        (56, {"arm.R": WR((-0.002, -0.046, 0.102)), "hand.R": ME((-80, 0, -120))}, EASE),   # R fingers to the mouth
        (62, {"arm.R": WR((-0.004, -0.044, 0.104))}, "auto"), (66, {"arm.R": WR((-0.000, -0.047, 0.101))}, "auto"), (70, {"arm.R": WR((-0.004, -0.044, 0.104))}, "auto"),
        (76, {"arm.R": WR((-0.020, -0.032, 0.070)), "hand.R": ME((0, 50, -70)), "arm.L": WL((0.002, -0.046, 0.102)), "hand.L": (-80, 0, -120)}, EASE),
        (84, {"arm.L": WL((0.004, -0.044, 0.104))}, "auto"), (88, {"arm.L": WL((0.000, -0.047, 0.101))}, "auto"), (92, {"arm.L": WL((0.004, -0.044, 0.104))}, "auto"),
        (100, {"arm.L": WL((0.014, -0.032, 0.056)), "arm.R": WR((-0.014, -0.032, 0.056)), "hand.L": (0, 0, -150), "hand.R": ME((0, 0, -150))}, EASE),   # on the belly
        (106, {"arm.L": WL((0.014, -0.036, 0.058)), "arm.R": WR((-0.014, -0.030, 0.054))}, FAST), (110, {"arm.L": WL((0.014, -0.032, 0.056)), "arm.R": WR((-0.014, -0.036, 0.058))}, FAST),
        (114, {"arm.L": WL((0.014, -0.036, 0.058)), "arm.R": WR((-0.014, -0.030, 0.054))}, FAST), (120, {"arm.L": WL((0.014, -0.032, 0.056)), "arm.R": WR((-0.014, -0.032, 0.056))}, EASE),
        (136, {"arm.L": WL((0.022, -0.030, 0.062)), "arm.R": WR((-0.022, -0.030, 0.062)), "hand.L": (0, 60, -60), "hand.R": ME((0, 60, -60))}, EASE),
    ])
    c.poses([(0, {"elbow.L": (1, 0.3, -0.7), "elbow.R": (-1, 0.3, -0.7), "curl.L": (40, 45, 50, 55), "curl.R": (40, 45, 50, 55)}), (16, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}, FAST), (40, {"curl.L": (40, 45, 50, 55), "curl.R": (40, 45, 50, 55)})])
    c.poses([(0, SEAT_FEET, EASE), (100, {"foot.L": (0.008, -0.024, 0, 22, -20, 10), "foot.R": MF((0.008, -0.020, 0, 26, -18, 8))}, EASE), (120, {"foot.L": (0.008, -0.024, 0, 22, -20, 10)}, EASE), (136, SEAT_FEET, EASE)])
    c.poses([(0, {"tail": (24, 20, 10, 46, 10, 46)}, EASE), (100, {"tail": (24, 30, 10, 60, 10, 70)}, EASE)])
    c.tail_lag = 4
    c.poses([(0, {"jaw": (0, 0, 0)}), (26, {"jaw": (10, 0, 0)}), (32, {"jaw": (2, 0, 0)}), (36, {"jaw": (8, 0, 0)}), (40, {"jaw": (1, 0, 0)}), (44, {"jaw": (8, 0, 0)}), (48, {"jaw": (1, 0, 0)}), (52, {"jaw": (7, 0, 0)}), (56, {"jaw": (2, 0, 0)}),
             (62, {"jaw": (6, 0, 0)}), (66, {"jaw": (2, 0, 0)}), (70, {"jaw": (6, 0, 0)}), (84, {"jaw": (6, 0, 0)}), (88, {"jaw": (2, 0, 0)}), (92, {"jaw": (6, 0, 0)}), (98, {"jaw": (0, 0, 0)})])
    ears(c, [(0, (0, 4), (0, -4), EASE), (16, (-14, 8), (-14, -8), EASE), (36, (6, 0), (6, 0), EASE), (100, (-10, 8), (-10, -8), EASE), (132, (0, 4), (0, -4), EASE)])
    c.poses([
        (0, {"face.smile": 0.6, "face.mouth_open": 0.1, "face.cheek_puff": 0.0, "face.brow_up": 0.3, "face.blink_L": 0, "face.blink_R": 0}),
        (14, {"face.mouth_open": 0.5, "face.brow_up": 0.6}),
        (28, {"face.mouth_open": 0.7, "face.cheek_puff": 0.2}),
        (36, {"face.mouth_open": 0.0, "face.cheek_puff": 1.0, "face.blink_L": 0.8, "face.blink_R": 0.8, "face.smile": 0.8}),
        (54, {"face.cheek_puff": 0.5, "face.blink_L": 0.2, "face.blink_R": 0.2}),
        (62, {"face.cheek_puff": 0.1, "face.mouth_open": 0.2, "face.blink_L": 0.0, "face.blink_R": 0.0}),
        (100, {"face.smile": 1.0, "face.blink_L": 0.85, "face.blink_R": 0.85, "face.brow_up": 0.6, "face.mouth_open": 0.1}),
        (122, {"face.smile": 0.9, "face.blink_L": 0.8, "face.blink_R": 0.8}),
        (134, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.6, "face.brow_up": 0.3}),
    ])
    c.extras["noBlink"] = [[30 / FPS, 56 / FPS], [96 / FPS, 130 / FPS]]
    c.events += [(16, "scoop", {}), (26, "bite", {}), (106, "pat", {})]
    return c


# =================================================================================
# DOOR_PULL — the two porters heave the fridge door open on the pull-cord the brigade keeps
# tied to the fridge handle (a loop of twine hanging to the counter). Tug-of-war tandem:
# door_pull (front rat) and door_pull_b (behind, hands higher on the rising cord, deeper
# lean). Grab, sink the weight; heave one: lean back, the door doesn't give, rebound; heave
# two, harder; a big wind-up; heave three: the gasket pops, the cord goes slack, the rat
# staggers back two steps and catches its balance, then leans back holding the door open
# (door_hold loops that). The cord's far end (DOOR_CORD ahead, DOOR_CORD_H up) moves toward
# the rats by meta.doorOpen[frame] metres once the door swings.
# =================================================================================
DOOR_CORD = 0.30      # front rat root -> where the cord meets the fridge handle (horizontal)
DOOR_CORD_H = 0.11    # handle height above the counter
DOOR_GAP = 0.080      # the anchor rat stands this far behind


def door_open_curve():
    return Curve([(0, 0.0), (20, 0.0, EASE), (28, 0.002), (34, 0.0, EASE), (46, 0.003), (52, 0.0, EASE), (66, 0.004), (72, 0.005, FAST), (80, 0.034, "auto"), (92, 0.050, EASE), (120, 0.052, EASE)], None)


def cord_z(back, slack=0.0):
    """cord height at root-space y for the rat at rank `back` (cord straight from the handle
    down to the front rat's hands at ~0.07)"""
    far = -(DOOR_CORD + back * DOOR_GAP)
    z_hand, y_hand = 0.070, -0.030 - back * 0.0
    slope = (DOOR_CORD_H - z_hand) / (DOOR_CORD - 0.030)
    return lambda y: z_hand + (y_hand - y) * slope + back * DOOR_GAP * slope - slack


def door_clip(name, back):
    N = 120
    c = Clip(name, N, loop=False)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    door = door_open_curve()
    Z = cord_z(back)
    lean = 1.0 + 0.3 * back
    # hands on the cord: left in front, right behind; they ride back with the cord after the pop
    yL0, yR0 = -0.052, -0.024
    hand = lambda y0, sd, dx: (lambda fr: W_of(sd, (dx, y0 + door(fr), Z(y0 + door(fr)) + 0.002)))
    c.fn("arm.L", hand(yL0, "L", 0.004))
    c.fn("arm.R", hand(yR0, "R", -0.004))
    c.poses([(0, {"hand.L": (-10, 30, -90), "hand.R": ME((-10, 30, -90)), "elbow.L": (1, 0.8, -0.5), "elbow.R": (-1, 0.8, -0.5)}), (0, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)}), (8, {"curl.L": (80, 85, 90, 90), "curl.R": (80, 85, 90, 90)}, FAST)])
    H0 = {"hips.loc": (0.0, 0.004, CROUCH - 0.004), "hips": (2, 0, 0), "spine_01": (4, 0, 0), "spine_02": (3, 0, 0), "chest": (2, 0, 0), "neck": (-6, 0, 0), "head": (-6, 0, 0)}
    heave = lambda k: {"hips.loc": (0.0, (0.014 + 0.006 * k) * lean, CROUCH - (0.010 + 0.004 * k) * lean), "hips": ((-14 - 9 * k) * lean, 0, 0), "spine_01": (4, 0, 0), "spine_02": (4, 0, 0), "chest": (4 + 2 * k, 0, 0), "neck": (2, 0, 0), "head": (4 + 3 * k, 0, 0)}
    reb = dict(H0, **{"hips.loc": (0.0, 0.003, CROUCH - 0.006), "hips": (6, 0, 0), "chest": (6, 0, 0), "head": (-8, 0, 0)})
    c.poses([
        (0, H0, EASE), (10, dict(H0, **{"hips.loc": (0.0, 0.000, CROUCH - 0.009), "hips": (8, 0, 0)}), EASE),
        (22, heave(0), EASE), (30, heave(0.25), "auto"), (34, reb, FAST),
        (46, heave(0.6), EASE), (50, heave(0.75), "auto"), (54, reb, FAST),
        (60, dict(reb, **{"hips.loc": (0.0, 0.000, CROUCH - 0.013), "hips": (12, 0, 0)}), EASE),
        (70, heave(1.2), EASE), (72, heave(1.3), FAST),
        (78, {"hips.loc": (0.0, 0.036 * lean, CROUCH - 0.012), "hips": (-34 * lean, -2, 4), "spine_01": (2, 0, 0), "chest": (-2, -2, 4), "neck": (8, 0, 0), "head": (10, -4, 6)}, FAST),
        (86, {"hips.loc": (0.0, 0.040 * lean, CROUCH - 0.016), "hips": (-16, 0, 0), "spine_01": (6, 0, 0), "chest": (6, 0, 0), "head": (-4, 0, 0)}, EASE),
        (96, {"hips.loc": (0.0, 0.036 * lean, CROUCH - 0.011), "hips": (-20 * lean, 0, 0), "spine_01": (5, 0, 0), "chest": (4, 0, 0), "neck": (2, 0, 0), "head": (-6, 2, 6)}, EASE),
        (120, {"hips.loc": (0.0, 0.036 * lean, CROUCH - 0.011), "hips": (-20 * lean, 0, 0), "spine_01": (5, 0, 0), "chest": (4, 0, 0), "neck": (2, 0, 0), "head": (-6, 2, 8)}, EASE),
    ])
    c.lags.update({"head": 1.5, "neck": 1, "chest": 0.8})
    fL0, fR0 = (0.006, -0.012, 0, 10, 0, 0), MF((0.006, 0.012, 0, 18, 0, 0))
    brace = lambda k: {"foot.L": (0.007, -0.020, 0, 10, -12 - 6 * k, 6 + 4 * k), "foot.R": MF((0.007, 0.016, 0, 18, 2 * k, 0))}
    c.poses([(0, {"foot.L": fL0, "foot.R": fR0}, EASE), (20, brace(0), EASE), (34, brace(0.2)), (46, brace(0.6), EASE), (54, brace(0.4)), (70, brace(1.2), EASE), (74, brace(1.2)),
             (77, {"foot.L": (0.007, -0.004, 0.012, 10, 20, -6)}, FAST), (82, {"foot.L": (0.007, 0.018, 0.000, 10, -6, 2)}, HIT),
             (85, {"foot.R": MF((0.007, 0.030, 0.008, 18, 14, -4))}, FAST), (90, {"foot.R": MF((0.007, 0.044, 0.0, 18, 0, 0))}, HIT),
             (100, {"foot.L": (0.007, 0.018, 0, 10, -10, 4), "foot.R": MF((0.007, 0.044, 0, 18, 0, 0))}, EASE), (120, {"foot.L": (0.007, 0.018, 0, 10, -10, 4)}, EASE)])
    c.poses([(0, {"knee.L": (0.2, -1, 0.2), "knee.R": (-0.2, -1, 0.2)})])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (22, {"tail": (14, 0, 16, 0, 10, 0)}), (34, {"tail": (-4, 4, 8, 6, 4, 10)}, FAST), (70, {"tail": (18, 0, 20, 0, 14, 0)}), (78, {"tail": (30, -10, 30, -20, 20, -40)}, FAST), (92, {"tail": (8, 10, 14, 16, 10, 24)}), (120, {"tail": (10, 6, 14, 10, 10, 20)})])
    c.tail_lag = 1.6
    ears(c, [(0, (0, 0), (0, 0), EASE), (22, (-12, 6), (-12, -6), EASE), (34, (4, 0), (4, 0), FAST), (70, (-18, 8), (-18, -8), EASE), (78, (20, -6), (24, 6), FAST), (90, (-4, 2), (-4, -2), EASE), (120, (2, 0), (2, 0), EASE)])
    c.poses([
        (0, {"face.brow_angry": 0.2, "face.cheek_puff": 0.0, "face.mouth_open": 0.0, "face.brow_up": 0.0, "face.smile": 0.0, "face.blink_L": 0, "face.blink_R": 0}),
        (22, {"face.brow_angry": 0.6, "face.cheek_puff": 0.7, "face.blink_L": 0.4, "face.blink_R": 0.4}), (34, {"face.cheek_puff": 0.1, "face.blink_L": 0.0, "face.blink_R": 0.0}, FAST),
        (46, {"face.cheek_puff": 0.85, "face.blink_L": 0.6, "face.blink_R": 0.6}), (54, {"face.cheek_puff": 0.1, "face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.2}, FAST),
        (70, {"face.brow_angry": 0.8, "face.cheek_puff": 1.0, "face.blink_L": 0.9, "face.blink_R": 0.9, "face.mouth_open": 0.0}),
        (78, {"face.brow_angry": 0.0, "face.brow_up": 1.0, "face.cheek_puff": 0.0, "face.mouth_open": 0.7, "face.blink_L": 0.0, "face.blink_R": 0.0}, FAST),
        (92, {"face.brow_up": 0.5, "face.mouth_open": 0.2, "face.smile": 0.6}),
        (120, {"face.brow_up": 0.3, "face.mouth_open": 0.05, "face.smile": 0.8}),
    ])
    c.extras["noBlink"] = [[20 / FPS, 80 / FPS]]
    c.events += [(8, "grab", {"hands": "LR"}), (72, "pop", {}), (80, "contact", {})]
    c.extras["doorOpen"] = [round(door(f), 4) for f in range(N + 1)]
    c.extras["cord"] = dict(far=(0, -(DOOR_CORD + back * DOOR_GAP), DOOR_CORD_H), back=back)
    c.extras["station"] = dict(kind="cord", far=(0, -(DOOR_CORD + back * DOOR_GAP), DOOR_CORD_H))
    return c


def door_hold_clip(name, back):
    """moving hold after door_pull: leaning back on the cord with the door open, weight
    drifting, a glance at the fridge light."""
    N = 90
    c = Clip(name, N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    lean = 1.0 + 0.3 * back
    Z = cord_z(back)
    op = door_open_curve()(120)
    drift = Curve([(0, 0.0, EASE), (45, 1.0, EASE)], N)
    hand = lambda y0, sd, dx: (lambda fr: W_of(sd, (dx, y0 + op + 0.002 * drift(fr), Z(y0 + op) + 0.002)))
    c.fn("arm.L", hand(-0.052, "L", 0.004))
    c.fn("arm.R", hand(-0.024, "R", -0.004))
    c.poses([(0, {"hand.L": (-10, 30, -90), "hand.R": ME((-10, 30, -90)), "elbow.L": (1, 0.8, -0.5), "elbow.R": (-1, 0.8, -0.5), "curl.L": (80, 85, 90, 90), "curl.R": (80, 85, 90, 90)})])
    P = {"hips.loc": (0.0, 0.036 * lean, CROUCH - 0.011), "hips": (-20 * lean, 0, 0), "spine_01": (5, 0, 0), "spine_02": (0, 0, 0), "chest": (4, 0, 0), "neck": (2, 0, 0), "head": (-6, 2, 8)}
    c.poses([(0, P, EASE), (40, dict(P, **{"hips.loc": (0.001, 0.038 * lean, CROUCH - 0.012), "hips": (-22 * lean, 1, -2), "head": (-4, -2, -10), "neck": (2, 0, -4)}), EASE), (70, dict(P, **{"head": (-8, 2, 10)}), EASE)])
    c.lags.update({"head": 3, "neck": 2})
    c.poses([(0, {"foot.L": (0.007, 0.018, 0, 10, -10, 4), "foot.R": MF((0.007, 0.044, 0, 18, 0, 0)), "knee.L": (0.2, -1, 0.2), "knee.R": (-0.2, -1, 0.2)})])
    c.poses([(0, {"tail": (10, 6, 14, 10, 10, 20)}, EASE), (45, {"tail": (10, -6, 14, -10, 10, -20)}, EASE)])
    c.tail_lag = 3
    c.poses([(0, {"face.smile": 0.7, "face.brow_up": 0.3, "face.cheek_puff": 0.2}), (40, {"face.smile": 0.5, "face.brow_up": 0.5, "face.cheek_puff": 0.35}), (70, {"face.smile": 0.75, "face.cheek_puff": 0.2})])
    c.extras["station"] = dict(kind="cord", far=(0, -(DOOR_CORD + back * DOOR_GAP) + op, DOOR_CORD_H))
    return c


def clip_door_pull():
    return door_clip("door_pull", 0)


def clip_door_pull_b():
    return door_clip("door_pull_b", 1)


def clip_door_hold():
    return door_hold_clip("door_hold", 0)


def clip_door_hold_b():
    return door_hold_clip("door_hold_b", 1)


# =================================================================================
# TIP_BIN — two rats side by side behind the compost bowl, which has been pushed to the
# counter edge (its centre TIP_IN inside the edge, the bottom already overhanging). Each
# grips the near rim in front of it; anticipation squat; heave: the near rim rises on an arc
# as the bowl rotates about the counter edge, the rats follow it forward a step, up on their
# toes; the scraps slide out over the far rim into the bin below; two hard shakes; a slow,
# controlled lowering (the weight shows: knees bend, they lean back against it); let go, a
# step back, a little hand-dust and a satisfied look. tip_bin = the rat on the left of the
# pair (bowl centre to its right), tip_bin_b = its mirror. The bowl frame (bottom centre,
# +Y up, +Z forward) is exported as the clip tool track (side R, name 'compost').
# =================================================================================
TIP_R, TIP_H, TIP_BOT = 0.087, 0.065, 0.048   # compost bowl rim radius, height, base radius
TIP_GAP = 0.080       # the two rats stand this far apart; the bowl centre is between them
TIP_IN = 0.020        # bowl centre inside the counter edge
TIP_NEAR = 0.026      # near rim this far ahead of the root at the start
TIP_MAX = 38.0        # tilt at the pour (deg)


def tip_clip(name, s):
    N = 132
    c = Clip(name, N, loop=False)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    c.tool_side, c.tool_name = "R", COMPOST
    cx = -s * TIP_GAP / 2
    near = math.sqrt(TIP_R ** 2 - cx ** 2)
    cy = -(TIP_NEAR + near)                 # bowl centre (root y; forward is -y)
    edge_y = cy - TIP_IN                    # counter edge line
    tilt = Curve([(0, 0.0), (22, 0.0, EASE), (26, -1.0, EASE), (40, TIP_MAX * 0.7, "auto"), (50, TIP_MAX, EASE), (56, TIP_MAX - 5, FAST), (59, TIP_MAX + 2, FAST), (62, TIP_MAX - 6, FAST), (65, TIP_MAX + 1, FAST), (72, TIP_MAX - 2, EASE), (98, 0.0, EASE), (101, 0.8, FAST), (104, 0.0, EASE), (132, 0.0)], None)

    def bowl_pt(local, fr):
        """bowl-local point (x, y fwd-negative, z) about its bottom centre -> root space"""
        a = math.radians(tilt(fr))
        p = Vector((cx + local[0], cy + local[1], local[2]))
        rel_y, rel_z = p.y - edge_y, p.z
        return Vector((p.x, edge_y + rel_y * math.cos(a) - rel_z * math.sin(a), rel_y * math.sin(a) + rel_z * math.cos(a)))

    def tool(fr):
        a = math.radians(tilt(fr))
        o = bowl_pt((0, 0, 0), fr)
        return tool_from_dir(o, (0, -math.sin(a), math.cos(a)), (0, -math.cos(a), -math.sin(a)))

    c.fn("tool", tool)
    # hands on the near rim in front of the rat (fingers over the lip)
    def rim(xh):
        dx = xh - cx
        return (dx, -math.sqrt(TIP_R ** 2 - dx ** 2), TIP_H)

    grip = Curve([(0, 0.0), (8, 0.0, EASE), (14, 1.0, EASE), (108, 1.0, EASE), (114, 0.0, EASE), (132, 0.0)], None)
    rest = lambda sd: Vector((0.020 if sd == "L" else -0.020, -0.030, 0.062))
    clap = Curve([(0, 0.0), (116, 0.0, EASE), (120, 1.0, FAST), (122, 0.4), (124, 1.0, FAST), (128, 0.0, EASE), (132, 0.0)], None)

    def arm(sd, xh):
        def f(fr):
            g = grip(fr)
            p = bowl_pt(rim(xh), fr) + Vector((0, 0.006, -0.006))
            r = rest(sd)
            if fr > 110:
                r = r + Vector((-(0.014 if sd == "L" else -0.014) * clap(fr), -0.006 * clap(fr), 0.010 * clap(fr)))
            return W_of(sd, tuple(r.lerp(p, g)))
        return f

    c.fn("arm.L", arm("L", 0.017))
    c.fn("arm.R", arm("R", -0.017))
    c.poses([(0, {"hand.L": (0, 60, -60), "hand.R": ME((0, 60, -60)), "elbow.L": (1, 0.5, -0.6), "elbow.R": (-1, 0.5, -0.6), "curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45)}, EASE),
             (14, {"hand.L": (40, 20, -90), "hand.R": ME((40, 20, -90)), "curl.L": (85, 90, 90, 90), "curl.R": (85, 90, 90, 90)}, EASE),
             (40, {"hand.L": (10, 20, -90), "hand.R": ME((10, 20, -90)), "elbow.L": (1, 0.3, -0.3), "elbow.R": (-1, 0.3, -0.3)}, EASE),
             (98, {"hand.L": (40, 20, -90), "hand.R": ME((40, 20, -90)), "elbow.L": (1, 0.5, -0.6), "elbow.R": (-1, 0.5, -0.6)}, EASE),
             (110, {"curl.L": (85, 90, 90, 90), "curl.R": (85, 90, 90, 90)}), (114, {"hand.L": (0, 30, -110), "hand.R": ME((0, 30, -110)), "curl.L": (10, 10, 15, 20), "curl.R": (10, 10, 15, 20)}, EASE)])
    # body: lean over the bowl, squat, heave up and forward (follow the rim), shakes, lower
    st = Curve([(0, 0.0), (8, 0.0, EASE), (16, 0.15, EASE), (26, 0.0, EASE), (40, 0.7, FAST), (50, 1.0, EASE), (72, 1.0, EASE), (98, 0.1, EASE), (110, 0.0, EASE), (132, 0.0)], None)
    sq = Curve([(0, 0.0), (10, 0.3, EASE), (20, 0.5, EASE), (26, 1.0, EASE), (36, -0.2, FAST), (50, -0.5, EASE), (72, -0.4, EASE), (86, 0.5, EASE), (100, 0.6, EASE), (110, 0.2, EASE), (120, 0.0, EASE), (132, 0.0)], None)
    sh = Curve([(0, 0.0), (54, 0.0), (56, -1.0, FAST), (59, 1.0, FAST), (62, -1.0, FAST), (65, 1.0, FAST), (70, 0.0, EASE), (132, 0.0)], None)
    back = Curve([(0, 0.0), (74, 0.0, EASE), (88, 1.0, EASE), (100, 0.6, EASE), (112, 0.0, EASE), (132, 0.0)], None)  # leaning back against the weight while lowering
    look = Curve([(0, 0.0), (112, 0.0, EASE), (122, 1.0, EASE), (132, 1.0)], None)
    c.fn("hips.loc", lambda fr: (0.0, -0.032 * st(fr) + 0.006 * back(fr), CROUCH - 0.004 - 0.012 * sq(fr) + 0.002 * st(fr)))
    c.fn("hips", lambda fr: (18 * (1 - st(fr)) + 8 * st(fr) + 10 * sq(fr) - 8 * back(fr), 0, 2 * sh(fr)))
    c.fn("spine_01", lambda fr: (8 - 6 * st(fr) - 3 * back(fr), 0, 0))
    c.fn("spine_02", lambda fr: (6 - 6 * st(fr) - 3 * back(fr), 0, 0))
    c.fn("chest", lambda fr: (6 - 10 * st(fr) + 3 * sq(fr) - 4 * back(fr), 1.5 * sh(fr), 3 * sh(fr)))
    c.fn("neck", lambda fr: (-10 + 2 * st(fr), 0, 0))
    c.fn("head", lambda fr: (-14 + 4 * st(fr) - 6 * look(fr), -s * 6 * look(fr), -s * 22 * look(fr) - 2 * sh(fr)))
    c.lags.update({"head": 1.5, "neck": 1, "chest": 0.5})
    # feet: planted, then the left steps forward to follow the rim, toes up at the top; back
    fl = Curve([(0, 0.0), (28, 0.0, EASE), (32, 0.5), (36, 1.0, HIT), (90, 1.0, EASE), (95, 0.5), (100, 0.0, HIT), (132, 0.0)], None)
    fr_ = Curve([(0, 0.0), (36, 0.0, EASE), (40, 0.5), (44, 1.0, HIT), (94, 1.0, EASE), (99, 0.5), (104, 0.0, HIT), (132, 0.0)], None)
    toe = Curve([(0, 0.0), (42, 0.0, EASE), (50, 1.0, EASE), (72, 1.0, EASE), (84, 0.0, EASE), (132, 0.0)], None)
    def foot(sd, k, y0, y1):
        def f(fr):
            u = k(fr)
            lift = math.sin(math.pi * u) if 0 < u < 1 else 0.0
            v = (0.005, y0 + (y1 - y0) * u, 0.009 * lift, 12 if sd == "L" else 14, 18 * lift - 6 * lift * u + 18 * toe(fr), -6 * toe(fr))
            return v if sd == "L" else MF(v)
        return f
    c.fn("foot.L", foot("L", fl, 0.004, -0.030))
    c.fn("foot.R", foot("R", fr_, 0.010, -0.018))
    c.fn("tail", lambda fr: (8 + 10 * sq(fr) + 6 * back(fr), 10 * sh(fr - 2), 14, 16 * sh(fr - 2), 10, 30 * sh(fr - 3)))
    c.tail_lag = 1.6
    ears(c, [(0, (0, 0), (0, 0), EASE), (26, (-14, 6), (-14, -6), EASE), (40, (14, -4), (14, 4), FAST), (56, (-10, 6), (10, -6), FAST), (62, (10, -6), (-10, 6), FAST), (72, (4, 0), (4, 0), EASE), (90, (-12, 6), (-12, -6), EASE), (122, (8, 0), (8, 0), EASE), (132, (4, 0), (4, 0), EASE)], lagL=1, lagR=1.6)
    c.poses([
        (0, {"face.brow_angry": 0.0, "face.cheek_puff": 0.0, "face.smile": 0.3, "face.brow_up": 0.1, "face.mouth_open": 0.0, "face.blink_L": 0, "face.blink_R": 0}),
        (14, {"face.brow_angry": 0.3, "face.smile": 0.1}),
        (26, {"face.cheek_puff": 0.9, "face.brow_angry": 0.7, "face.blink_L": 0.5, "face.blink_R": 0.5, "face.smile": 0.0, "face.brow_up": 0.0}),
        (42, {"face.cheek_puff": 0.0, "face.brow_angry": 0.0, "face.brow_up": 0.7, "face.mouth_open": 0.45, "face.blink_L": 0.0, "face.blink_R": 0.0}, FAST),
        (56, {"face.mouth_open": 0.1, "face.brow_angry": 0.45, "face.cheek_puff": 0.5}),
        (72, {"face.brow_angry": 0.2, "face.cheek_puff": 0.3}),
        (88, {"face.brow_angry": 0.5, "face.cheek_puff": 0.7, "face.blink_L": 0.3, "face.blink_R": 0.3}),
        (106, {"face.brow_angry": 0.0, "face.cheek_puff": 0.0, "face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.4}),
        (124, {"face.smile": 0.9, "face.brow_up": 0.5}),
        (132, {"face.smile": 0.75, "face.brow_up": 0.3}),
    ])
    c.extras["noBlink"] = [[24 / FPS, 44 / FPS], [84 / FPS, 100 / FPS]]
    c.events += [(14, "grab", {"hands": "LR"}), (26, "anticipate", {}), (44, "pour", {}), (56, "shake", {}), (62, "shake", {}), (104, "settle", {}), (112, "release", {"hands": "LR"})]
    c.extras.update(grip="rim", load=dict(center=(cx, cy, 0.0), edge=edge_y, r=TIP_R, h=TIP_H, pair=s))
    c.extras["tiltDeg"] = [round(tilt(f), 3) for f in range(N + 1)]
    c.extras["station"] = dict(kind="load", r=TIP_R, h=TIP_H, edge=(0, edge_y, 0))
    return c


def clip_tip_bin():
    return tip_clip("tip_bin", 1)


def clip_tip_bin_b():
    return tip_clip("tip_bin_b", -1)


CLIPS = [clip_scrub, clip_dry, clip_sweep, clip_rope_lower, clip_rope_haul, clip_rope_lower_b, clip_rope_haul_b,
         clip_lookout, clip_sleep, clip_wake, clip_eat, clip_eat_b, clip_eat_c, clip_door_pull, clip_door_pull_b, clip_door_hold, clip_door_hold_b, clip_tip_bin, clip_tip_bin_b]
