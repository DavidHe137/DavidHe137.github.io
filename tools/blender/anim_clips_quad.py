"""Quadruped locomotion and posture transitions (SPEC §20b). Lead-owned.

The rats move on all fours and rear up onto their haunches to work. Everything here is
measured from the armature being baked (anim_lib.CURRENT_REST), and posture is authored
with absolute `aim.<bone>` channels, so the clips survive the character track's new rig.

Clips:
  quad_walk   lateral-sequence walk (LH, LF, RH, RF), duty 0.68
  quad_trot   diagonal pairs, duty 0.5
  scurry      half-bound (hind pair nearly together, fronts split), duty 0.38, spine flex
  rear_up     fours -> reared on the haunches, both front paws together at the chest
  settle      reared -> fours
  reared_idle the neutral reared work pose (station clips start and end here), breathing,
              nose twitch, ear flicks
  fours_idle  standing on all fours, looking about

Facts used (docs/facts/animation.json): rats walk with a lateral-sequence gait, trot with
diagonal pairs and switch to a half-bound when fast; at a walk the duty factor is about
0.65-0.7; stride frequency is about 1.5-2 Hz at a walk and 4-6 Hz at a run. Their back is
arched and the hips sit low, and they rear on the haunches with the tail as a prop.
"""

import math
from mathutils import Vector
import anim_lib as L
from anim_common import MX, ME, MF, lerp

# ------------------------------------------------------------------ tunables (named, §21)
WALK = dict(name="quad_walk", N=20, duty=0.68, stride_k=0.55, lift=0.010, offs=dict(LH=0.0, LF=0.25, RH=0.5, RF=0.75), bob=0.0018, flex=2.0)
TROT = dict(name="quad_trot", N=12, duty=0.50, stride_k=0.75, lift=0.013, offs=dict(LH=0.0, RF=0.02, RH=0.5, LF=0.52), bob=0.0028, flex=4.0)
SCURRY = dict(name="scurry", N=9, duty=0.38, stride_k=1.05, lift=0.016, offs=dict(LH=0.0, RH=0.06, LF=0.46, RF=0.58), bob=0.0050, flex=14.0)
HIP_CROUCH = 0.70      # hip joint height on fours, as a fraction of hind leg length (+ ankle)
SHOULDER_REACH = 0.86  # shoulder height on fours, as a fraction of front limb length (+ wrist)
STANCE_W_HIND = 0.80   # hind paws: fraction of the rest hip width
STANCE_W_FRONT = 0.55  # front paws: fraction of the rest shoulder (upper_arm head) width
REAR_LEAN = 12.0       # degrees forward of vertical for the reared chest
REAR_HIP_K = 0.58      # hip joint height when reared, x hind leg length (+ ankle): sitting on the haunches
REAR_FOOT_FWD = 0.15   # how far forward of the hip joint the hind feet plant when reared, x hind leg length
REAR_PELVIS = 62.0     # degrees the pelvis pitches up when reared (character contract v0.1)
PAWS_TOGETHER = 0.008  # half-gap between the front paws when reared


def _R():
    R = L.CURRENT_REST
    assert R is not None, "anim_clips_quad needs anim_lib.CURRENT_REST (run via anim_build.py)"
    return R


def _len(R, a, b):
    return (R.head(b) - R.head(a)).length


def measure(R):
    m = {}
    m["hind_len"] = _len(R, "thigh.L", "shin.L") + _len(R, "shin.L", "foot.L")
    m["front_len"] = _len(R, "upper_arm.L", "forearm.L") + _len(R, "forearm.L", "hand.L")
    m["ankle_z"] = R.head("foot.L").z
    m["hip_z"] = R.head("thigh.L").z
    m["hip_w"] = abs(R.head("thigh.L").x)
    m["sh_w"] = abs(R.head("upper_arm.L").x)
    m["spine_len"] = (R.head("chest") - R.head("hips")).length + _len(R, "chest", "neck") * 0.5
    return m


SPINE = ["hips", "spine_01", "spine_02", "chest"]


def _dir(pitch_deg):
    """Forward-ish direction (armature: forward = -Y) pitched up by pitch_deg."""
    a = math.radians(pitch_deg)
    return (0.0, -math.cos(a), math.sin(a))


def _updir(lean_deg):
    """Up-ish direction leaning forward by lean_deg."""
    a = math.radians(lean_deg)
    return (0.0, -math.sin(a), math.cos(a))


def fours_aims(arch=1.0, flex=0.0, head_pitch=35.0):
    """Arched back: rump rises into the back, descends to the shoulders. flex>0 rounds it."""
    # the pelvis (hips) carries the thighs and the tail, so it only tips forward a little; the
    # spine above it takes the bend to horizontal
    # spine segments point along the back (rump -> shoulders): it rises out of the pelvis and
    # descends to the shoulders (an arched back). The tail root is aimed explicitly because it
    # hangs off the pelvis.
    pitches = [22 * arch + flex, 8 * arch + flex * 0.4, -6 * arch - flex * 0.4, -18 * arch - flex]
    a = {f"aim.{b}": _dir(p) for b, p in zip(SPINE, pitches)}
    a["aim.neck"] = _dir(28)
    a["aim.head"] = _dir(-head_pitch * 0.4)  # muzzle (head -> nose) a little below level
    a["aim.tail_01"] = (0.0, 0.95, -0.12 + flex * 0.004)
    return a


def reared_aims(lean=REAR_LEAN, curl=0.0, head_down=10.0):
    # the pelvis tips up only REAR_PELVIS (character's 'rear' test pose: 62 deg); the spine above
    # takes the rest, so the rump skin is not over-rotated
    leans = [90 - REAR_PELVIS, lean + 14, lean + 6, lean]
    a = {f"aim.{b}": _updir(l + curl * (i - 1.5) * 4) for i, (b, l) in enumerate(zip(SPINE, leans))}
    a["aim.neck"] = _updir(lean + 18 + head_down * 0.5)
    a["aim.head"] = _dir(-head_down)  # muzzle about level, a touch down toward the paws
    a["aim.tail_01"] = (0.0, 0.75, -0.66)  # tail laid back along the counter as a prop
    return a


def posed_points(R, hips_loc, aims, names):
    """FK the posture (no clip) and return posed head positions for `names`."""
    pose = L.Pose(R)
    pose.hips_loc = Vector(hips_loc)
    Dc, P = pose.fk()
    for n in R.order:
        k = "aim." + n
        if k in aims:
            b = R.bones[n]
            ref = L.AIM_REF.get(n)
            y0 = ((R.head(ref) if ref and R.has(ref) else b["tail"]) - b["head"]).normalized()
            pose.set_total(n, y0.rotation_difference(Vector(aims[k]).normalized()), Dc)
            Dc, P = pose.fk()
    return {n: P[n].copy() for n in names}


def fours_base(R, m, droop_search=True):
    """Hips height + aims such that the shoulders sit at SHOULDER_REACH of the front limb."""
    hz = m["ankle_z"] + HIP_CROUCH * m["hind_len"] - m["hip_z"]
    best = None
    for arch in [x * 0.1 for x in range(0, 31)] if droop_search else [1.0]:
        aims = fours_aims(arch)
        P = posed_points(R, (0, 0, hz), aims, ["upper_arm.L", "thigh.L"])
        target = 0.006 + SHOULDER_REACH * m["front_len"]
        err = abs(P["upper_arm.L"].z - target)
        if best is None or err < best[0]:
            best = (err, arch, P)
    _, arch, P = best
    return dict(hips_z=hz, arch=arch, shoulder=P["upper_arm.L"], hip=P["thigh.L"])


def _paw_path(phi, duty, stride, lift):
    """Returns (fwd, z, u_stance or None) of one paw relative to its neutral spot."""
    if phi < duty:
        u = phi / duty
        return stride * (0.5 - u), 0.0, u
    u = (phi - duty) / (1 - duty)
    s = u * u * (3 - 2 * u)
    return -stride * 0.5 + stride * s, lift * math.sin(math.pi * u) ** 0.8, None


def gait(G):
    R = _R()
    m = measure(R)
    base = fours_base(R, m)
    N, duty = G["N"], G["duty"]
    stride = G["stride_k"] * m["spine_len"]
    v = stride / (duty * N)  # m per frame
    c = L.Clip(G["name"], N, loop=True)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    sh, hp = base["shoulder"], base["hip"]
    wrist_r = {s: R.head(f"hand.{s}") for s in "LR"}
    ankle_r = {s: R.head(f"foot.{s}") for s in "LR"}

    def phase(fr, key):
        return ((fr / N) + G["offs"][key]) % 1.0

    for s, sg in (("L", 1), ("R", -1)):
        # hind: foot channel is an offset of the flat-foot ankle from its rest spot
        def hind(fr, s=s, sg=sg):
            fwd, z, u = _paw_path(phase(fr, s + "H"), duty, stride, G["lift"])
            x = sg * m["hip_w"] * STANCE_W_HIND - ankle_r[s].x
            y = (hp.y - ankle_r[s].y) - fwd + 0.004
            roll = 0.0
            if u is not None and u > 0.72:
                roll = 28 * ((u - 0.72) / 0.28) ** 1.5  # heel peels off late in stance (plantigrade)
            toe = 18 * math.sin(math.pi * min(1, (phase(fr, s + "H") - duty) / (1 - duty))) if u is None else 0
            return (x, y, z, 0.0, roll, toe)

        c.fn(f"foot.{s}", hind)
        c.fn(f"knee.{s}", lambda fr, sg=sg: (0.25 * sg, -1, 0.2))

        # front: wrist target in root space, under the shoulder
        def front(fr, s=s, sg=sg):
            fwd, z, u = _paw_path(phase(fr, s + "F"), duty, stride, G["lift"] * 0.9)
            tx = sg * m["sh_w"] * STANCE_W_FRONT
            ty = sh.y - 0.006 - fwd
            tz = 0.006 + z
            return (tx - wrist_r[s].x, ty - wrist_r[s].y, tz - wrist_r[s].z)

        c.fn(f"arm.{s}", front)
        c.fn(f"handaim.{s}", lambda fr: (0.0, -1.0, -0.25))
        c.fn(f"elbow.{s}", lambda fr, sg=sg: (0.25 * sg, 1.0, -0.2))

    # body: bob twice per cycle (once for the bound), spine flex, head steady
    twice = G["name"] != "scurry"

    def hips(fr):
        ph = 2 * math.pi * fr / N * (2 if twice else 1)
        return (0.0, 0.0, base["hips_z"] + G["bob"] * math.cos(ph))

    c.fn("hips.loc", hips)
    aim0 = fours_aims(base["arch"])
    for k in aim0:
        def aimf(fr, k=k):
            ph = 2 * math.pi * fr / N
            flex = G["flex"] * math.sin(ph) if not twice else G["flex"] * 0.3 * math.sin(2 * ph)
            sway = math.sin(ph) * 0.04  # lateral weave of the spine
            a = fours_aims(base["arch"], flex=flex, head_pitch=35 - flex * 0.6)[k]
            if k.startswith("aim.spine") or k == "aim.chest":
                a = (a[0] + sway * (1 if k != "aim.chest" else -1), a[1], a[2])
            return a

        c.fn(k, aimf)
    c.extras["rootSpeed"] = v * L.FPS
    c.extras["posture"] = "fours"
    c.extras["gait"] = dict(duty=duty, stride=stride, offs=G["offs"])
    for key, label in (("LF", "pawL"), ("RF", "pawR"), ("LH", "footL"), ("RH", "footR")):
        f = int(round(((-G["offs"][key]) % 1.0) * N)) % N
        c.events.append((f, "footfall", {"paw": label}))
    return c


def quad_walk():
    return gait(WALK)


def quad_trot():
    return gait(TROT)


def scurry():
    return gait(SCURRY)


# ------------------------------------------------------------------ reared posture
def reared_keys(R, m, breath=0.0, look=0.0):
    """Hips low on the haunches (thighs forward, heels down), spine up, paws together."""
    hz = m["ankle_z"] + REAR_HIP_K * m["hind_len"] - m["hip_z"]
    aims = reared_aims(curl=breath * 0.5, head_down=10 - look)
    P = posed_points(R, (0, 0.006, hz), aims, ["chest", "upper_arm.L", "upper_arm.R", "head"])
    chest = P["chest"]
    out = {"hips.loc": (0, 0.006, hz)}
    out.update(aims)
    hp_y = R.head("thigh.L").y + 0.006
    for s, sg in (("L", 1), ("R", -1)):
        ax = R.head(f"foot.{s}")
        out[f"foot.{s}"] = (sg * m["hip_w"] * 0.85 - ax.x, -REAR_FOOT_FWD * m["hind_len"] - ax.y + hp_y, 0.0, sg * -14.0, 0.0, 0.0)
        out[f"knee.{s}"] = (0.5 * sg, -1, 0.5)
        w = R.head(f"hand.{s}")
        tgt = Vector((sg * PAWS_TOGETHER, chest.y - 0.022, chest.z - 0.004 + breath * 0.002))
        out[f"arm.{s}"] = tuple(tgt - w)
        out[f"handaim.{s}"] = (-0.15 * sg, -0.55, 0.82)  # paws up and in, holding together
        out[f"elbow.{s}"] = (0.6 * sg, 0.3, -1.0)
    return out


def _arm_setup(c):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}


def fours_keys(R, m):
    base = fours_base(R, m)
    out = {"hips.loc": (0, 0, base["hips_z"])}
    out.update(fours_aims(base["arch"]))
    sh, hp = base["shoulder"], base["hip"]
    for s, sg in (("L", 1), ("R", -1)):
        ax = R.head(f"foot.{s}")
        out[f"foot.{s}"] = (sg * m["hip_w"] * STANCE_W_HIND - ax.x, (hp.y - ax.y) + 0.004, 0.0, 0.0, 0.0, 0.0)
        out[f"knee.{s}"] = (0.25 * sg, -1, 0.2)
        w = R.head(f"hand.{s}")
        out[f"arm.{s}"] = (sg * m["sh_w"] * STANCE_W_FRONT - w.x, sh.y - 0.006 - w.y, 0.006 - w.z)
        out[f"handaim.{s}"] = (0.0, -1.0, -0.25)
        out[f"elbow.{s}"] = (0.25 * sg, 1.0, -0.2)
    return out


def _mix(a, b, u):
    out = {}
    for k in a:
        if k in b and isinstance(a[k], tuple):
            out[k] = tuple(x + (y - x) * u for x, y in zip(a[k], b[k]))
        else:
            out[k] = a[k]
    return out


def rear_up():
    """Fours -> reared: weight rocks back onto the haunches, chest lifts, paws come together."""
    R = _R(); m = measure(R)
    c = L.Clip("rear_up", 16, loop=False)
    _arm_setup(c)
    F, Rr = fours_keys(R, m), reared_keys(R, m)
    # anticipation: a little dip forward, then the push back and up, a small overshoot, settle
    dip = _mix(F, F, 0)
    dip["hips.loc"] = (0, -0.002, F["hips.loc"][2] - 0.003)
    over = _mix(F, Rr, 1.0)
    over.update(reared_aims(lean=REAR_LEAN - 6, head_down=4))
    c.poses([(0, F, "ease"), (3, dip, "ease"), (10, _mix(F, Rr, 0.85), "fast"), (13, over, "auto"), (16, Rr, "ease")])
    c.face = {}
    c.poses([(0, {"face.ear_up": 0.0}), (10, {"face.ear_up": 0.6}), (16, {"face.ear_up": 0.2})])
    c.extras.update(posture="reared", fromPosture="fours")
    return c


def settle():
    """Reared -> fours: the front drops forward, paws reach for the counter, the body follows."""
    R = _R(); m = measure(R)
    c = L.Clip("settle", 14, loop=False)
    _arm_setup(c)
    F, Rr = fours_keys(R, m), reared_keys(R, m)
    reach = _mix(Rr, F, 0.55)
    for s in "LR":
        reach[f"arm.{s}"] = tuple(x + d for x, d in zip(F[f"arm.{s}"], (0, -0.006, 0.006)))
    land = dict(F)
    land["hips.loc"] = (0, 0, F["hips.loc"][2] - 0.0025)
    c.poses([(0, Rr, "ease"), (6, reach, "fast"), (10, land, "hit"), (14, F, "ease")])
    c.extras.update(posture="fours", fromPosture="reared")
    return c


def reared_idle():
    R = _R(); m = measure(R)
    N = 90
    c = L.Clip("reared_idle", N, loop=True)
    _arm_setup(c)
    keys = []
    for f in range(0, N + 1, 15):
        b = 0.5 + 0.5 * math.sin(2 * math.pi * f / N * 2)
        look = 6 * math.sin(2 * math.pi * f / N)
        keys.append((f, reared_keys(R, m, breath=b, look=look), "auto"))
    c.poses(keys)
    c.poses([(0, {"face.nose_twitch": 0.0}), (20, {"face.nose_twitch": 0.0}), (23, {"face.nose_twitch": 0.9}), (26, {"face.nose_twitch": 0.0}), (29, {"face.nose_twitch": 0.8}), (32, {"face.nose_twitch": 0.0}), (90, {"face.nose_twitch": 0.0})])
    c.extras.update(posture="reared")
    return c


def fours_idle():
    R = _R(); m = measure(R)
    N = 120
    c = L.Clip("fours_idle", N, loop=True)
    _arm_setup(c)
    F = fours_keys(R, m)
    look_l, look_r = dict(F), dict(F)
    look_l["aim.head"] = (0.45, -0.88, 0.12)   # muzzle directions (head -> nose)
    look_r["aim.head"] = (-0.4, -0.9, 0.18)
    sniff = dict(F)
    sniff["aim.head"] = (0.0, -0.8, -0.6)
    c.poses([(0, F, "ease"), (25, look_l, "ease"), (55, look_l, "ease"), (70, sniff, "ease"), (85, look_r, "ease"), (110, F, "ease"), (120, F, "ease")])
    c.poses([(0, {"face.nose_twitch": 0.0}), (70, {"face.nose_twitch": 0.0}), (72, {"face.nose_twitch": 1.0}), (74, {"face.nose_twitch": 0.1}), (76, {"face.nose_twitch": 1.0}), (79, {"face.nose_twitch": 0.0}), (120, {"face.nose_twitch": 0.0})])
    c.extras.update(posture="fours")
    return c


def _bend_keys(R, m, F, Rr, fwd=0.012):
    """reared rat folding down to the counter: haunches stay, chest tips forward, both paws on the
    surface just in front of the shoulders, nose over them (head stays clear of the body)."""
    b = _mix(Rr, F, 0.62)
    for s, sg in (("L", 1), ("R", -1)):
        a = F[f"arm.{s}"]
        b[f"arm.{s}"] = (sg * PAWS_TOGETHER * 1.6 + (a[0] - sg * m["sh_w"] * STANCE_W_FRONT) , a[1] - fwd, a[2] + 0.002)
        b[f"handaim.{s}"] = (-0.1 * sg, -0.9, -0.4)
        b[f"elbow.{s}"] = (0.5 * sg, 0.6, -0.6)
    b["aim.head"] = (0.0, -0.75, -0.66)
    return b


def pick_up():
    """§23c: reared pick-up (replaces the biped stoop that nose-dived on the quad rig): fold down,
    both paws close on the object, a little tug, sit back up holding it at the chest."""
    R = _R(); m = measure(R)
    c = L.Clip("pick_up", 32, loop=False)
    _arm_setup(c)
    F, Rr = fours_keys(R, m), reared_keys(R, m)
    bend = _bend_keys(R, m, F, Rr)
    tug = dict(bend)
    tug["hips.loc"] = (bend["hips.loc"][0], bend["hips.loc"][1] + 0.002, bend["hips.loc"][2] + 0.002)
    hold = reared_keys(R, m, breath=0.6)
    c.poses([(0, Rr, "ease"), (9, bend, "ease"), (13, bend, "ease"), (16, tug, "fast"), (25, hold, "ease"), (32, Rr, "ease")])
    c.poses([(0, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)}), (11, {"curl.L": (10, 10, 15, 20), "curl.R": (10, 10, 15, 20)}), (13, {"curl.L": (65, 70, 75, 80), "curl.R": (65, 70, 75, 80)}, "fast"), (32, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    c.poses([(0, {"face.ear_up": 0.2, "face.nose_twitch": 0.0}), (10, {"face.nose_twitch": 0.9}), (12, {"face.nose_twitch": 0.0}), (24, {"face.ear_up": 0.7}), (32, {"face.ear_up": 0.2})])
    c.events.append((13, "grab", {"hands": "LR"}))
    c.extras.update(posture="reared", grip="hands")
    return c


def put_down():
    """reared put-down: fold down with the object, set it on the surface, let go, sit back up."""
    R = _R(); m = measure(R)
    c = L.Clip("put_down", 30, loop=False)
    _arm_setup(c)
    F, Rr = fours_keys(R, m), reared_keys(R, m)
    bend = _bend_keys(R, m, F, Rr, fwd=0.016)
    hold = reared_keys(R, m, breath=0.6)
    c.poses([(0, hold, "ease"), (10, bend, "ease"), (16, bend, "ease"), (24, _mix(bend, Rr, 0.7), "ease"), (30, Rr, "ease")])
    c.poses([(0, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}), (13, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}), (15, {"curl.L": (10, 10, 15, 20), "curl.R": (10, 10, 15, 20)}, "fast"), (30, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)})])
    c.events.append((14, "release", {"hands": "LR"}))
    c.extras.update(posture="reared", grip="hands")
    return c


def sit():
    """§23c: sitting = on the haunches like a rat (replaces the biped legs-out sit and its planted
    paw): reared base, chest a little lower, paws resting together on the belly, slow breathing."""
    R = _R(); m = measure(R)
    N = 120
    c = L.Clip("sit", N, loop=True)
    _arm_setup(c)
    keys = []
    for f in range(0, N + 1, 20):
        b = 0.5 + 0.5 * math.sin(2 * math.pi * f / N * 2)
        k = reared_keys(R, m, breath=b, look=4 * math.sin(2 * math.pi * f / N))
        k.update(reared_aims(lean=REAR_LEAN + 10, curl=0.3 + 0.1 * b, head_down=14))
        for sd in "LR":
            a = k[f"arm.{sd}"]
            k[f"arm.{sd}"] = (a[0], a[1] + 0.004, a[2] - 0.014)  # paws lower, resting on the belly
        keys.append((f, k, "auto"))
    c.poses(keys)
    c.extras.update(posture="reared", seated=True, noPlant=True)
    return c


CLIPS = [quad_walk, quad_trot, scurry, rear_up, settle, reared_idle, fours_idle, pick_up, put_down, sit]

# ------------------------------------------------------------------ pair carry (§23a)
CARRY_N = 16          # frames per waddle cycle (2 steps): a brisk little shuffle
CARRY_STRIDE = 0.022  # per step
CARRY_PAW_UP = 0.012  # paws a little higher than the neutral hold (lifting a handle)


def carry_pair():
    """Two rats carry a heavy thing (the pot) by its handles: reared on the haunches, a short
    waddling shuffle, weight thrown back, tail out as a counterweight. The director IKs the paws
    onto the object's socket_carry_a/b; this clip supplies the body. Loops; posture reared."""
    R = _R(); m = measure(R)
    N = CARRY_N
    c = L.Clip("carry_pair", N, loop=True)
    _arm_setup(c)
    base = reared_keys(R, m)
    v = 2 * CARRY_STRIDE / N  # m per frame
    for k, val in base.items():
        if k.startswith(("foot.", "hips.loc", "arm.", "aim.")):
            continue
        c.fn(k, lambda fr, val=val: val)

    def foot(fr, s):
        ph = (fr / N + (0.0 if s == "L" else 0.5)) % 1.0
        f0 = base[f"foot.{s}"]
        duty = 0.62
        if ph < duty:
            u = ph / duty
            fwd, z = CARRY_STRIDE * (0.5 - u), 0.0
        else:
            u = (ph - duty) / (1 - duty)
            fwd, z = -CARRY_STRIDE * 0.5 + CARRY_STRIDE * (u * u * (3 - 2 * u)), 0.006 * math.sin(math.pi * u)
        return (f0[0], f0[1] - fwd, f0[2] + z, f0[3], 0.0, 8.0 * z / 0.006)

    for s in "LR":
        c.fn(f"foot.{s}", lambda fr, s=s: foot(fr, s))

    def hips(fr):
        h = base["hips.loc"]
        ph = 2 * math.pi * fr / N
        return (h[0] + 0.0022 * math.sin(ph), h[1] + 0.002, h[2] - 0.0015 + 0.0012 * abs(math.cos(ph)))

    c.fn("hips.loc", hips)
    lean_back = 6.0  # weight thrown back against the load
    aims0 = reared_aims(lean=REAR_LEAN - lean_back)
    for k, d0 in aims0.items():
        def aimf(fr, k=k, d0=d0):
            ph = 2 * math.pi * fr / N
            sway = 0.05 * math.sin(ph) if k != "aim.head" else -0.03 * math.sin(ph)
            return (d0[0] + sway, d0[1], d0[2])
        c.fn(k, aimf)
    P = posed_points(R, base["hips.loc"], aims0, ["chest"])
    chest = P["chest"]
    for s, sg in (("L", 1), ("R", -1)):
        w = R.head(f"hand.{s}")
        c.fn(f"arm.{s}", lambda fr, sg=sg, w=w: tuple(Vector((sg * (PAWS_TOGETHER + 0.004), chest.y - 0.024, chest.z + CARRY_PAW_UP + 0.001 * math.sin(2 * math.pi * fr / N))) - w))
    c.fn("aim.tail_01", lambda fr: (0.02 * math.sin(2 * math.pi * fr / N), 0.85, -0.25))
    c.poses([(0, {"face.mouth_open": 0.15}), (N // 2, {"face.mouth_open": 0.25}), (N, {"face.mouth_open": 0.15})])
    c.extras.update(posture="reared", rootSpeed=v * L.FPS, carry=dict(pawHeight=float(chest.z + CARRY_PAW_UP), side=0.03))
    for f, lab in ((0, "footL"), (N // 2, "footR")):
        c.events.append((f, "footfall", {"paw": lab}))
    return c


CLIPS.append(carry_pair)
