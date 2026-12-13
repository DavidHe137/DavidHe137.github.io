"""Beat-domain authoring layer for the stylised rat dance moves (dance track, moves unit).

Builds on the animation track's D-space solver (tools/blender/anim_lib.py, checked out
locally, not committed): clips are key-posed on a small control rig (FK spine/head, IK
legs with heel/ball roll, IK arms in chest or root space) and solved per sample.

What this layer adds:
  * **Beats are the time unit.** Keys, lags and clip length are written in beats at
    123 BPM; the bake samples 15 times per beat (30.75 Hz, ~= the 30 fps authoring rate)
    so every beat and half-beat lands exactly on a key and N-beat clips last exactly
    N * 60/123 s.
  * **Spline tail.** The tail is posed as a direction field along its length,
    (pitch, yaw) per arclength s in [0,1], or a direction vector (lassos, flicks), sampled
    with a per-segment time lag (ripple). It is carried by the hips and kept off the
    ground.
  * **Baked secondary motion.** Ears, whiskers and the tail tip are damped springs that
    chase the authored pose, so head hits make ears flop and hips bounces make the tail
    ripple. Loops are simulated for two warm-up cycles so the seam is clean.
  * **dance_meta** helpers: contacts derived from the solved feet, face curves, accents.
"""

import math
import os
import bpy
from mathutils import Vector, Quaternion

import anim_lib as L
from anim_lib import Clip, Curve, E

BPM = 123.0
SPB = 15  # samples per beat
SEC_PER_BEAT = 60.0 / BPM
FPS = 30
FPB = FPS * SEC_PER_BEAT  # Blender frames per beat at 30 fps (14.634)

# ---------------------------------------------------------------------------------
# small helpers (mirror conventions copied from the animation track)
# ---------------------------------------------------------------------------------


def MX(v):
    return (-v[0],) + tuple(v[1:])


def ME(v):
    return (v[0], -v[1], -v[2])


def MF(v):
    v = tuple(v) + (0,) * (6 - len(v))
    return (-v[0], v[1], v[2], -v[3], v[4], v[5])


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def scl(a, k):
    return tuple(x * k for x in a)


# Rig landmarks. Clips are authored on the quadruped proxy (dance_moves_proxy.py: shoulder
# joint 0.046 m, hip joint 0.040 m on all fours). set_rig() reads the rig being baked and
# metric channels are mapped onto it (DanceClip.get), so a re-proportioned rat.glb only
# needs a re-run. Call set_rig() BEFORE building clips so helpers can read RIG.
REF = dict(shoulder_z=0.046, thigh_z=0.040)
RIG = dict(s_arm=1.0, s_leg=1.0, rump=Vector((0, 0.034, 0.044)), center=Vector((0, -0.004, 0.0)),
           hand_L=Vector((0.0125, -0.029, 0.0045)), foot_L=Vector((0.016, 0.032, 0.0055)), chest=Vector((0, -0.014, 0.052)))
NEUTRAL_TAIL = (-2, 0, 14, 0, 30, 0)  # tail6: (pitch0, yaw0, bend_pitch, bend_yaw, tip_pitch, tip_yaw)
REAR_TILT = -60.0  # canonical reared spine pitch (hips + spine), degrees about X


def set_rig(rest):
    RIG["s_arm"] = rest.head("upper_arm.L").z / REF["shoulder_z"]
    RIG["s_leg"] = rest.head("thigh.L").z / REF["thigh_z"]
    RIG["rump"] = rest.head("hips")
    RIG["hand_L"] = rest.head("hand.L")
    RIG["foot_L"] = rest.head("foot.L")
    RIG["chest"] = rest.head("chest")
    c = (rest.head("hand.L") + rest.head("foot.L")) * 0.5
    RIG["center"] = Vector((0.0, c.y, 0.0))
    return dict(RIG)


CORE = {}  # torso bone -> inner-core capsule radius (m), fitted to the rig's rest mesh


def set_body(arm):
    """Fit the conservative inner-core capsule radius of each torso bone to the rig's rest
    mesh (0.9 x the nearest distance from the bone segment to the vertices it dominates);
    the same rule dance_moves_check.py uses. Paw targets are kept outside these."""
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.vertex_groups and len(o.data.vertices) > 2000]
    CORE.clear()
    if not meshes:
        return CORE
    body = max(meshes, key=lambda m: len(m.data.vertices))
    Mw = arm.matrix_world
    gi = {g.index: g.name for g in body.vertex_groups}
    own = {n: [] for n in ("hips", "spine_01", "spine_02", "chest", "neck", "head")}
    for v in body.data.vertices:
        if v.groups:
            g = max(v.groups, key=lambda g: g.weight)
            if gi.get(g.group) in own:
                own[gi[g.group]].append(body.matrix_world @ v.co)
    for nm, pts in own.items():
        if not pts or nm not in arm.data.bones:
            continue
        bn = arm.data.bones[nm]
        a, b = Mw @ bn.head_local, Mw @ bn.tail_local
        CORE[nm] = 0.9 * min(_seg_dist(p, a, b)[0] for p in pts)
    # ellipsoid proxy of the REAL surface per bone: the axis-aligned (rest armature axes)
    # extent of the vertices each bone dominates, as an offset from the bone head; rigid
    # with the bone (D-space: posed point = P[b] + Dc[b] @ offset)
    ELL.clear()
    allown = {}
    for v in body.data.vertices:
        if v.groups:
            g = max(v.groups, key=lambda g: g.weight)
            nm = gi.get(g.group)
            if nm in ELL_BONES:
                allown.setdefault(nm, []).append(body.matrix_world @ v.co)
    # the muzzle and nose are separate mesh objects: they belong to the head's volume
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.split(".")[0] in ("mouth", "nose") and o.vertex_groups:
            gio = {g.index: g.name for g in o.vertex_groups}
            for v in o.data.vertices:
                if v.groups:
                    nm = gio.get(max(v.groups, key=lambda g: g.weight).group)
                    if nm in ("head", "jaw", "nose"):
                        allown.setdefault("jaw" if nm == "jaw" else "head", []).append(o.matrix_world @ v.co)
    for nm, pts in allown.items():
        if nm not in arm.data.bones or len(pts) < 8:
            continue
        h = Mw @ arm.data.bones[nm].head_local
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        c = (lo + hi) * 0.5 - h
        sax = (hi - lo) * 0.5 * 0.95
        sax = Vector((max(sax.x, 0.002), max(sax.y, 0.002), max(sax.z, 0.002)))
        ELL[nm] = (c, sax, lo.z)  # lo.z: rest bottom of this part (may sit at/below the floor)
    # each part's ellipsoid bottom AT REST (identity D): the floor rule is relative to it, so the
    # rest pose itself never needs a lift
    global ELBOW_R
    if "forearm.L" in arm.data.bones and "forearm.L" in allown:
        e = Mw @ arm.data.bones["forearm.L"].head_local
        near = [p for p in allown["forearm.L"] if (p - e).length < 0.008]
        ELBOW_R = (e.z - min(p.z for p in near)) if near else 0.0
    ELL_REST.clear()
    for nm, (c, sax, _) in ELL.items():
        h = Mw @ arm.data.bones[nm].head_local
        ELL_REST[nm] = (h + c).z - 1.15 * sax.z
    return CORE


ELL_REST = {}


ELL = {}
ELL_BONES = ("head", "jaw", "neck", "chest", "spine_02", "spine_01", "hips", "upper_arm.L", "upper_arm.R", "forearm.L", "forearm.R",
             "thigh.L", "thigh.R", "shin.L", "shin.R")
# floor-lift parts: torso + upper limbs. The distal limbs (forearm/shin) end at a planted paw;
# their tilted ellipsoid "bottom" dips below the real wrist and caused constant false lifts.
ELL_FLOOR = ("head", "jaw", "neck", "chest", "spine_02", "spine_01", "hips", "upper_arm.L", "upper_arm.R", "thigh.L", "thigh.R")


def ell_minz(P, Dc, b):
    c, sx, _ = ELL[b]
    C = P[b] + Dc[b] @ c
    M = Dc[b].to_matrix()
    k = 1.15  # the inscribed AABB ellipsoid misses the box corners once the part rotates
    return C.z - k * math.sqrt((M[2][0] * sx.x) ** 2 + (M[2][1] * sx.y) ** 2 + (M[2][2] * sx.z) ** 2)


def floor_deficit(pose):
    """How far the body/limb ellipsoids dip below the floor (each part is allowed down to
    min(0.6 mm, its own rest bottom)). Positive = lift the hips by this much."""
    if not ELL:
        return 0.0
    Dc, P = pose.fk()
    worst = 0.0
    for b in ELL_FLOOR:
        if b in ELL and b in P:
            allow = min(ELL_REST.get(b, 0.0), 0.0031)  # never lower than at rest, nor than 3.1 mm (safety for the AABB ellipsoid)
            worst = max(worst, allow - ell_minz(P, Dc, b))
    # elbows: the forearm's lowest skin sits ELBOW_R below the elbow joint; keep it >= 1.5 mm up
    for s in ("L", "R"):
        nm = f"forearm.{s}"
        if nm in P and ELBOW_R:
            worst = max(worst, 0.0015 - (P[nm].z - ELBOW_R))
    return worst


ELBOW_R = 0.0


def ell_push(p, P, Dc, bones, margin=0.004, xy_only=False):
    """Push point p out of the ellipsoids of the given bones (+ margin in metres)."""
    for b in bones:
        if b not in ELL or b not in P:
            continue
        c, sx, _ = ELL[b]
        R = Dc[b]
        q = R.inverted() @ (p - P[b]) - c
        s2 = Vector((sx.x + margin, sx.y + margin, sx.z + margin))
        e = (q.x / s2.x) ** 2 + (q.y / s2.y) ** 2 + (q.z / s2.z) ** 2
        if e >= 1.0:
            continue
        if xy_only:  # slide along the floor only
            dvec = Vector((p.x - (P[b] + R @ c).x, p.y - (P[b] + R @ c).y, 0.0))
            if dvec.length < 1e-6:
                dvec = Vector((0, -1, 0))
            dvec.normalize()
            for _ in range(40):
                q = R.inverted() @ (p - P[b]) - c
                if (q.x / s2.x) ** 2 + (q.y / s2.y) ** 2 + (q.z / s2.z) ** 2 >= 1.0:
                    break
                p = p + dvec * 0.001
            continue
        if q.length < 1e-6:
            q = Vector((0, -1, 0)) * 1e-3
        q = q / math.sqrt(max(e, 1e-9))
        p = P[b] + R @ (c + q)
    return p


def _seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    q = a + ab * t
    return (p - q).length, q


def push_out(p, P, Dc, rest, bones=("head", "neck"), margin=0.0045, xy_only=False):
    """Move point p out of the inner cores of the given torso bones (+ margin)."""
    for nm in bones:
        if nm not in CORE:
            continue
        b = rest.bones[nm]
        a = P[nm]
        e = a + Dc[nm] @ (b["tail"] - b["head"])
        d, q = _seg_dist(p, a, e)
        r = CORE[nm] + margin
        if d < r:
            n = (p - q)
            if xy_only:  # planted paws slide out sideways/forward only (never off the floor)
                n.z = 0.0
                if n.length < 1e-6:
                    n = Vector((0, -1, 0))
                n.normalize()
                # solve |q + n*s - p|... simply step along n until outside
                for _ in range(24):
                    if _seg_dist(p, a, e)[0] >= r:
                        break
                    p = p + n * 0.001
                continue
            if n.length < 1e-6:
                n = Vector((0, -1, 0))
            p = q + n.normalized() * r
    return p


def foot_spin(foot, deg, side, kind="foot"):
    """Limb channel (x,y,z,yaw,...) carried round the body centre by a whole-body turn."""
    foot = tuple(foot) + (0,) * (6 - len(foot))
    ref = RIG["hand_L"] if kind == "paw" else RIG["foot_L"]
    gp = Vector((ref.x if side == "L" else -ref.x, ref.y, 0.0))
    r = E(0, 0, deg)
    C = RIG["center"]
    p = r @ (gp + Vector(foot[:3]) - C) + C - gp
    return (p.x, p.y, foot[2], foot[3] + deg, foot[4], foot[5])


# ---------------------------------------------------------------------------------
# Clip
# ---------------------------------------------------------------------------------
class DanceClip(Clip):
    def __init__(self, name, beats, loop=True, kind="groove"):
        super().__init__("dance_" + name, beats, loop)
        self.short = name
        self.beats = beats
        self.arm_mode = {"L": "fk", "R": "fk"}  # front legs are solved by solve_front_legs()
        self.arm_space = {"L": "chest", "R": "chest"}
        self.tail_follow = 0.4  # how much the tail direction field turns with the hips
        self.tail_fn = None  # (t, s) -> (pitch, yaw) degrees or Vector
        self.tail_seg_lag = 0.05  # beats of lag per tail segment
        self.springs = dict(ears=1.0, whiskers=1.0, tail=1.0, belly=1.0)
        self.meta = dict(
            beats=beats, loop=loop, accents=[], downbeat=[], energy="mid", kind=kind,
            travel=[0.0, 0.0], turn=0.0, space=0.06, personality=[], source="rat", credit="original",
        )

    def get(self, c, fr, default=None):
        v = super().get(c, fr, default)
        if c == "hips.loc" and getattr(self, "_lift", 0.0) and v is not None:
            v = (v[0], v[1], v[2] + self._lift / max(RIG["s_leg"], 1e-6))  # (scaled back up by s_leg below)
        if v is None or (RIG["s_arm"] == 1.0 and RIG["s_leg"] == 1.0):
            return v
        if c == "hips.loc":
            return tuple(x * RIG["s_leg"] for x in v)
        if c in ("foot.L", "foot.R"):
            v = tuple(v)
            return tuple(x * RIG["s_leg"] for x in v[:3]) + v[3:]
        if c in ("paw.L", "paw.R"):  # chest-held paw targets (pawc) are authored for the character rig's reach
            v = tuple(v)
            return tuple(x * RIG["s_arm"] for x in v[:3]) + v[3:]
        return v

    # key() replaces a channel; poses() merges keys into it (same beat -> later wins)
    def key(self, channel, keys):
        self._raw = getattr(self, "_raw", {})
        self._raw[channel] = list(keys)
        self._rebuild(channel)

    def _rebuild(self, channel):
        byf = {}
        for k in self._raw[channel]:
            byf[round(k[0], 5)] = k
        keys = [byf[f] for f in sorted(byf)]
        if self.loop:
            keys = [k for k in keys if k[0] < self.length - 1e-6] or keys[:1]
        cur = Curve(keys, self.length if self.loop else None)
        if channel.startswith("face."):
            self.face[channel[5:]] = cur
        else:
            self.ch[channel] = cur

    def poses(self, frames_poses):
        self._raw = getattr(self, "_raw", {})
        touched = set()
        for item in frames_poses:
            fr, pd = item[0], item[1]
            mode = item[2] if len(item) > 2 else "auto"
            for c, v in pd.items():
                if isinstance(v, tuple) and len(v) == 2 and isinstance(v[1], str):
                    v, m = v
                else:
                    m = mode
                self._raw.setdefault(c, []).append((fr, v, m))
                touched.add(c)
        for c in touched:
            self._rebuild(c)

    # tail6 channel -> default tail fn
    def tail_dir(self, t, s):
        if self.tail_fn is not None:
            return self.tail_fn(t, s)
        v = self.get("tail6", t, NEUTRAL_TAIL)
        p0, y0, bp, by, tp, ty = tuple(v) + (0,) * (6 - len(v))
        p0, bp = p0 + TAIL_ARC[0], bp + TAIL_ARC[1]  # base droops toward the floor, length arcs up
        w = max(0.0, (s - 0.5) / 0.5)
        return (p0 + bp * s + tp * TAIL_TIP * w * w, y0 + by * s + ty * w * w)


def _dir(pv):
    if isinstance(pv, Vector):
        return pv.normalized()
    p, y = math.radians(pv[0]), math.radians(pv[1])
    return Vector((math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p))).normalized()


TAIL = L.TAIL
TAIL_ARC = (-24.0, 12.0)
TAIL_TIP = 0.6  # tip curl gain: the character rig's long thin tail turns into a pole at full curl


def _fabrik(pts, lens, target, iters=14):
    root = pts[0].copy()
    if (target - root).length >= sum(lens) * 0.999:
        d = (target - root).normalized()
        out = [root]
        for L_ in lens:
            out.append(out[-1] + d * L_)
        return out
    pts = [p.copy() for p in pts]
    for _ in range(iters):
        pts[-1] = target.copy()
        for i in range(len(pts) - 2, -1, -1):
            pts[i] = pts[i + 1] + (pts[i] - pts[i + 1]).normalized() * lens[i]
        pts[0] = root.copy()
        for i in range(1, len(pts)):
            pts[i] = pts[i - 1] + (pts[i] - pts[i - 1]).normalized() * lens[i - 1]
    return pts


def apply_tail(clip, rest, pose, t):
    """Write tail D rotations from the clip's direction field (with per-segment lag).
    clip.tail_reach(t) -> (weight, k, target_fn(pose) -> Vector) pulls the head of tail bone
    k+1 (i.e. the end of the first k+1 segments) to a target (e.g. the hands) with FABRIK."""
    tails = [n for n in TAIL if rest.has(n)]
    Dc, P = pose.fk()
    n = len(tails)
    # tail_follow blends only the hips' pitch/roll; a whole-body spin is inherited in full
    # (slerping a >180 deg yaw from identity flips the short way: a one-frame tail pop mid-spin)
    sp = getattr(clip, "spin", None)
    q_spin = E(0, 0, sp(t)) if sp else Quaternion()
    hips_q = q_spin @ Quaternion().slerp(q_spin.inverted() @ Dc["hips"], getattr(clip, "tail_follow", 1.0))
    gz = 0.0055  # tail bone tips stay this far above the floor (the tail mesh has thickness)
    lens, dirs = [], []
    for i, tn in enumerate(tails):
        s = i / (n - 1)
        tt = t - clip.tail_seg_lag * i
        if not clip.loop:
            tt = max(tt, 0.0)
        dirs.append(hips_q @ _dir(clip.tail_dir(tt, s)))
        b = rest.bones[tn]
        lens.append((b["tail"] - b["head"]).length)
    reach = clip.tail_reach(t) if getattr(clip, "tail_reach", None) else None
    if reach and reach[0] > 1e-4:
        w, k, fn = reach
        target = fn(pose)
        pts = [P[tails[0]].copy()]
        for i in range(k + 1):
            pts.append(pts[-1] + dirs[i] * lens[i])
        sol = _fabrik(pts, lens[: k + 1], target)
        for i in range(k + 1):
            dn = (sol[i + 1] - sol[i]).normalized()
            dirs[i] = dirs[i].lerp(dn, min(1.0, w)).normalized()
    head = P[tails[0]].copy()
    # the FK parent of the first tail bone is the FULL hips (or whatever it hangs off), not the
    # tail_follow blend used to orient the field: using hips_q here aimed reared tails ~40 deg
    # into the floor (found by dance_moves_check.py)
    prev_total = Dc[rest.bones[tails[0]]["parent"]]
    for i, tn in enumerate(tails):
        d = dirs[i]
        b = rest.bones[tn]
        r = (b["tail"] - b["head"]).normalized()
        ln = lens[i]
        tip = head + d * ln
        if tip.z < gz:  # lie along the ground instead of piercing it
            dz = max(-1.0, min(1.0, (gz - head.z) / ln))
            hor = Vector((d.x, d.y, 0.0))
            if hor.length < 1e-6:
                hor = Vector((0, 1, 0))
            hor.normalize()
            d = hor * math.sqrt(max(0.0, 1 - dz * dz)) + Vector((0, 0, dz))
        total = r.rotation_difference(d)
        pose.D[tn] = prev_total.inverted() @ total
        prev_total = total
        head = head + d * ln
    pose._cache = None


def floor_clamp_tail(rest, pose, gz=0.0055):
    """Re-walk the tail chain with FK; any segment whose tip would dip below gz is laid
    along the floor instead (same rule as apply_tail), keeping the chain's later segments'
    local rotations."""
    tails = [n for n in TAIL if rest.has(n)]
    Dc, P = pose.fk()
    if all(P[n].z >= gz - 1e-4 for n in tails[1:]) and (P[tails[-1]] + Dc[tails[-1]] @ (rest.bones[tails[-1]]["tail"] - rest.bones[tails[-1]]["head"])).z >= gz - 1e-4:
        return
    prev_total = Dc[rest.bones[tails[0]]["parent"]]
    head = P[tails[0]].copy()
    for tn in tails:
        b = rest.bones[tn]
        r = (b["tail"] - b["head"])
        ln = r.length
        total = prev_total @ pose.D[tn]
        d = (total @ r).normalized()
        if (head + d * ln).z < gz:
            dz = max(-1.0, min(1.0, (gz - head.z) / ln))
            hor = Vector((d.x, d.y, 0.0))
            if hor.length < 1e-6:
                hor = Vector((0, 1, 0))
            hor.normalize()
            d2 = hor * math.sqrt(max(0.0, 1 - dz * dz)) + Vector((0, 0, dz))
            total = d.rotation_difference(d2) @ total
            pose.D[tn] = prev_total.inverted() @ total
            d = d2
        prev_total = total
        head = head + d * ln
    pose._cache = None


def apply_spin(c, keys, steps=None):
    """Whole-body turn (degrees, + = turn to the rat's left) about the body centre: hips yaw
    (pivoting at the rump) plus a hips.loc correction, and all four keyed limbs carried round.
    Call after keying hips/hips.loc/foot.*/paw.*."""
    # never a looping curve: a full turn ends at -360 == 0, and a looping curve would unwind it
    sc = Curve(keys, None)
    hb, hl = c.ch.pop("hips"), c.ch.pop("hips.loc")
    rump, C = RIG["rump"], RIG["center"]
    off = Vector((rump.x - C.x, rump.y - C.y, 0.0))

    def hloc(t):
        r = E(0, 0, sc(t)) @ off
        return add(hl(t), tuple(r - off))

    c.ch["hips"] = lambda t: add(hb(t), (0, 0, sc(t)))
    c.ch["hips.loc"] = hloc
    def stepped(windows):
        """Limb yaw that holds while planted (no skating) and catches up to the body's spin
        angle only during the limb's swing windows [(lift, land), ...]."""
        windows = sorted(windows)

        def ang(t):
            prev = sc(0.0)
            for a, b_ in windows:
                if t < a:
                    return prev
                if t < b_:
                    u = (t - a) / (b_ - a)
                    u = u * u * (3 - 2 * u)
                    return prev + (sc(b_) - prev) * u
                prev = sc(b_)
            return prev
        return ang

    for ch, side, kind in (("foot.L", "L", "foot"), ("foot.R", "R", "foot"), ("paw.L", "L", "paw"), ("paw.R", "R", "paw")):
        if ch in c.ch:
            f = c.ch.pop(ch)
            la = stepped(steps[ch]) if steps and ch in steps else sc
            c.ch[ch] = (lambda f, side, kind, la: lambda t: foot_spin(f(t), la(t), side, kind))(f, side, kind, la)
    c.spin = sc
    return sc


def hands_mid(pose):
    Dc, P = pose.fk()
    return (P["prop.L"] + P["prop.R"]) * 0.5


def hand_pt(side):
    def f(pose):
        Dc, P = pose.fk()
        return P[f"prop.{side}"].copy()
    return f


def solve_front_legs(clip, rest, pose, t):
    """Front legs: blend between a planted paw on the ground ('paw.<s>' = x,y,z offset from the
    rest paw, yaw, roll; root space) and a paw held up in front of the reared chest
    ('pawc.<s>' = offset from the chest joint in upright-chest axes, 'pawh.<s>' = paw euler in
    those axes). 'pawr.<s>' is the blend (0 ground, 1 chest). 'elbow.<s>' is the pole."""
    if not rest.has("upper_arm.L"):
        return
    Dc, P = pose.fk()
    R0i = E(REAR_TILT, 0, 0).inverted()
    for s in ("L", "R"):
        sg = 1 if s == "L" else -1
        w = max(0.0, min(1.0, clip.get(f"pawr.{s}", t, 0.0) or 0.0))
        g = tuple(clip.get(f"paw.{s}", t, (0, 0, 0, 0, 0))) + (0,) * 5
        if g[2] < 0.003 and g[4] < 0:  # a paw at/near the floor never rolls its fingers down into it
            g = g[:4] + (g[4] * max(0.0, g[2] / 0.003),) + g[5:]
        rest_paw = rest.head(f"hand.{s}")
        gw = rest_paw + Vector(g[:3])
        gq = E(0, 0, g[3]) @ E(g[4], 0, 0)
        if w > 1e-4:
            cv = Vector(tuple(clip.get(f"pawc.{s}", t, (0.008 * sg, -0.018, -0.006)))[:3])
            hv = tuple(clip.get(f"pawh.{s}", t, (0, 0, 0)))
            Dch = Dc["chest"] @ R0i
            cw = P["chest"] + Dch @ cv
            cq = Dch @ E(*hv)
            wpos = gw.lerp(cw, w)
            wq = gq.slerp(cq, w)
            # held paws never sink into the head / neck (chin-held, groom, stir...)
            wpos = push_out(wpos, P, Dc, rest, ("head", "neck", "chest"), margin=0.0075)
            wpos = ell_push(wpos, P, Dc, ("head", "jaw", "neck", "chest", "spine_02", "spine_01"), margin=0.011)
        else:
            wpos, wq = gw, gq
            wpos = push_out(wpos, P, Dc, rest, ("head", "neck"), margin=0.004, xy_only=True)
        if w < 0.5:  # (mostly) planted paws: slide out from under the chest/neck/head, never lift
            wpos = ell_push(wpos, P, Dc, ("head", "jaw", "neck", "chest", "spine_02"), margin=0.006, xy_only=True)
        # the wrist never sinks below its rest height (the paw flat on the floor): blends between
        # ground and chest targets can otherwise pass under the floor while the body is still low
        if wpos.z < rest_paw.z:
            wpos = Vector((wpos.x, wpos.y, rest_paw.z))
        if w > 1e-4:  # near the floor the paw keeps its flat ground orientation (fingers never dig in)
            k = max(0.0, min(1.0, (wpos.z - rest_paw.z) / 0.010))
            wq = gq.slerp(cq, w * k)
        # elbow pole: keyed 'elbow.<s>' (ground default: back) blended by the rear weight toward
        # the held pole -- out/down-back for paws at the chest, out and down-forward as the paw
        # rises past the chin (a backward pole folds a raised arm behind the head)
        # out-of-reach targets: the IK would stop on the shoulder->target line, which for a far,
        # low target ends UNDER the floor; keep the target's height, pull it in horizontally
        sh = P[f"upper_arm.{s}"]
        ua, fa = rest.bones[f"upper_arm.{s}"], rest.bones[f"forearm.{s}"]
        reach = 0.95 * ((ua["tail"] - ua["head"]).length + (fa["tail"] - fa["head"]).length)  # stay out of the IK's soft zone
        dv = wpos - sh
        if w < 0.5 and dv.length > reach and abs(dv.z) < reach:
            hz = Vector((dv.x, dv.y, 0.0))
            hl = math.sqrt(max(reach * reach - dv.z * dv.z, 0.0))
            if hz.length > 1e-6:
                wpos = Vector((sh.x, sh.y, wpos.z)) + hz.normalized() * hl
        pole = Vector(tuple(clip.get(f"elbow.{s}", t, (0.3 * sg, 1.0, 0.1)))[:3])
        if w > 1e-4:
            up = min(1.0, max(0.0, (cv.z - 0.010) / 0.014))
            up = up * up * (3 - 2 * up)
            held = Vector((0.7 * sg, 0.6, -0.5)).lerp(Vector((1.0 * sg, -0.2, -0.8)), up)
            pole = pole.lerp(held, w)
        pose.solve_chain(f"upper_arm.{s}", f"forearm.{s}", f"hand.{s}", wpos, pole, Dc, P)
        pose.set_total(f"hand.{s}", wq, Dc)
        Dc, P = pose.fk()
    pose._cache = None


def lift_needed(clip, rest, t):
    """Hips lift that clears the floor; iterated, because with planted paws/feet a raised hip
    raises the elbows/knees by less than the lift itself."""
    lift = 0.0
    for _ in range(4):
        clip._lift = lift
        p = L.solve_frame(clip, rest, t)
        solve_front_legs(clip, rest, p, t)
        d = floor_deficit(p)
        if d < 2e-4:
            break
        lift += d * 1.2
    clip._lift = 0.0
    return lift


def smooth_lifts(lifts, loop, win=4, blur=3):
    """Dilate (max over +-win samples) then box-blur (+-blur, twice) the per-sample lift so it
    eases on and off instead of popping frame to frame; never below the raw need."""
    n = len(lifts)
    idx = (lambda i: i % n) if loop else (lambda i: min(max(i, 0), n - 1))
    d = [max(lifts[idx(i + k)] for k in range(-win, win + 1)) for i in range(n)]
    for _ in range(2):
        d = [sum(d[idx(i + k)] for k in range(-blur, blur + 1)) / (2 * blur + 1) for i in range(n)]
    return [max(a, b) for a, b in zip(d, lifts)]


def solve(clip, rest, t, lift=0.0):
    """Solve one sample; `lift` (m) raises the hips (the bake passes a smoothed floor lift)."""
    clip._lift = lift
    p = L.solve_frame(clip, rest, t)
    solve_front_legs(clip, rest, p, t)
    clip._lift = 0.0
    apply_tail(clip, rest, p, t)
    return p


# ---------------------------------------------------------------------------------
# secondary springs (baked follow-through)
# ---------------------------------------------------------------------------------
SPRING_CHAINS = {
    # chains, omega, zeta, max deviation per segment (deg), base inertia
    # (per-segment deviations compose down the chain: 12 tail segments x 10 deg = a 120 deg pole,
    # so the tail clamp is small per segment)
    "ears": ([["ear_01.L", "ear_02.L"], ["ear_01.R", "ear_02.R"]], 2 * math.pi * 1.9, 0.22, 35.0, 1.0),
    "whiskers": ([["whiskers.L"], ["whiskers.R"]], 2 * math.pi * 4.5, 0.28, 20.0, 1.0),
    "tail": ([[f"tail_{i:02d}" for i in range(3, 15)]], 2 * math.pi * 1.6, 0.45, 4.5, 0.55),
}


def _tip(rest, n, P, Dc):
    b = rest.bones[n]
    return P[n] + Dc[n] @ (b["tail"] - b["head"])


def apply_springs(clip, rest, poses, dt):
    """poses: list of Pose for consecutive samples (already includes warm-up cycles).
    Modifies D of the spring bones in place."""
    fks = [p.fk() for p in poses]
    sub = 4
    h = dt / sub
    for key, (chains, w, z, maxdeg, inertia) in SPRING_CHAINS.items():
        amt = clip.springs.get(key, 1.0) * (0.0 if os.environ.get("DM_NOSPRING") == key else 1.0)
        if amt <= 0:
            continue
        for chain in chains:
            chain = [c for c in chain if rest.has(c)]
            if not chain:
                continue
            # desired heads/tips per sample
            state = None
            for fi, (pose, (Dc, P)) in enumerate(zip(poses, fks)):
                Dc = {k: v.copy() for k, v in Dc.items()}
                P = {k: v.copy() for k, v in P.items()}
                tgt = [(P[c], _tip(rest, c, P, Dc)) for c in chain]
                if state is None:
                    state = [[(tp - hp), Vector()] for hp, tp in tgt]  # relative tip offset, velocity
                    prev_tgt = tgt
                # integrate substeps toward the interpolated target (relative tip vectors);
                # the base acceleration (head motion) enters as an inertial force
                for k in range(sub):
                    a = (k + 1) / sub
                    for j, (hp, tp) in enumerate(tgt):
                        ph, pt = prev_tgt[j]
                        cur_rel = (pt - ph).lerp(tp - hp, a)
                        x, v = state[j]
                        acc = (cur_rel - x) * (w * w) - v * (2 * z * w)
                        v = v + acc * h
                        x = x + v * h
                        x = x.normalized() * cur_rel.length
                        state[j] = [x, v]
                # base inertia: shift of the head between samples pushes the tips back
                for j, (hp, tp) in enumerate(tgt):
                    ph, pt = prev_tgt[j]
                    base_move = hp - ph
                    x, v = state[j]
                    x = (x - base_move * inertia * amt)
                    x = x.normalized() * (tp - hp).length
                    state[j] = [x, v]
                prev_tgt = tgt
                # write rotations: blend desired -> dynamic by amt
                parent_total = None
                for j, c in enumerate(chain):
                    hp, tp = tgt[j]
                    des = (tp - hp).normalized()
                    dyn = state[j][0].normalized()
                    rd = des.rotation_difference(dyn)
                    if rd.angle > math.radians(maxdeg):
                        rd = Quaternion(rd.axis, math.radians(maxdeg))
                    corr = Quaternion().slerp(rd, min(1.0, amt))
                    newtot = corr @ Dc[c]
                    par = rest.bones[c]["parent"]
                    ptot = parent_total if parent_total is not None else Dc[par]
                    pose.D[c] = ptot.inverted() @ newtot
                    parent_total = newtot
                pose._cache = None


# ---------------------------------------------------------------------------------
# bake
# ---------------------------------------------------------------------------------
def sample_times(clip):
    n = int(round(clip.beats * SPB))
    return [i / SPB for i in range(n + 1)]


FACE_BONES = ("eye.", "lid_", "brow.", "jaw", "nose", "ik_")  # left unkeyed when untouched (face rig, IK targets)


def belly_track(clip, all_t, start, M, dt):
    """Belly squash amount per output sample: authored 'belly' channel plus a damped spring
    driven by the hips' vertical acceleration (the belly lands a moment after the body).
    + = squashed wide and short, - = stretched. None when nothing moves."""
    amt = clip.springs.get("belly", 1.0)
    z = [clip.get("hips.loc", t, (0, 0, 0))[2] for t in all_t]
    w, zeta, gain = 2 * math.pi * 3.0, 0.3, 60.0 * amt
    x = v = 0.0
    out = []
    for i in range(len(z)):
        a = 0.0
        if 0 < i < len(z) - 1:
            a = (z[i + 1] - 2 * z[i] + z[i - 1]) / (dt * dt)
        for _ in range(4):
            h = dt / 4
            acc = -w * w * x - 2 * zeta * w * v + a * gain
            v += acc * h
            x += v * h
        out.append(x + (clip.get("belly", all_t[i], 0.0) or 0.0))
    out = out[start:]
    if clip.loop:
        out[-1] = out[0]
    if max(abs(k) for k in out) < 0.02:
        return None
    return [max(-1.0, min(1.0, k)) for k in out]


def bake(clip, arm_obj):
    rest = L.Rest(arm_obj)
    set_rig(rest)
    times = sample_times(clip)
    M = len(times) - 1
    dt = SEC_PER_BEAT / SPB
    if clip.loop:
        warm = 2
        all_t = [((k % M) / SPB) for k in range(warm * M)] + times
    else:
        warm = 0
        all_t = list(times)
    raw = [lift_needed(clip, rest, t) for t in all_t]
    lifts = smooth_lifts(raw, clip.loop)
    clip._lifts = raw
    poses = [solve(clip, rest, t, l) for t, l in zip(all_t, lifts)]
    apply_springs(clip, rest, poses, dt)
    for p in poses:  # the springs can dip the tail; keep every tail joint above the floor
        floor_clamp_tail(rest, p)
    poses = poses[warm * M:]
    if clip.loop:
        poses[-1] = poses[0]
    clip._poses = poses
    clip._rest = rest
    belly = belly_track(clip, all_t, warm * M, M, dt)
    lf = getattr(clip, "_lifts", [0.0])
    print("LIFT", clip.name, "max %.1f mm" % (max(lf) * 1000), "frames %d%%" % (100 * sum(1 for x in lf if x > 1e-4) / max(len(lf), 1)))
    print("BELLY", clip.name, "none" if belly is None else (round(min(belly), 2), round(max(belly), 2)))

    if arm_obj.animation_data is None:
        arm_obj.animation_data_create()
    act = bpy.data.actions.new(clip.name)
    act.use_fake_user = True
    slot = act.slots.new(id_type="OBJECT", name=arm_obj.name)
    arm_obj.animation_data.action = act
    arm_obj.animation_data.action_slot = slot
    frames = [t * FPB for t in times]
    data = {n: [] for n in rest.order}
    hips = []
    for p in poses:
        for n in rest.order:
            qr = rest.bones[n]["q"]
            data[n].append(qr.inverted() @ p.D[n] @ qr)
        hq = rest.bones["hips"]["q"]
        hips.append(hq.inverted() @ p.hips_loc)
    for n, qs in data.items():
        for i in range(1, len(qs)):
            if qs[i].dot(qs[i - 1]) < 0:
                qs[i].negate()
    # round one-sample snaps of the head ("hit" keys on the beat read as pops at 30 Hz):
    # 3-tap [1/4, 1/2, 1/4] on head + neck only (legs untouched: plants must not slide)
    for n in ("neck", "head"):
        if n not in data:
            continue
        qs = data[n]
        m = len(qs)
        out = []
        for i in range(m):
            a_ = qs[(i - 1) % m if clip.loop else max(i - 1, 0)]
            c_ = qs[(i + 1) % m if clip.loop else min(i + 1, m - 1)]
            b_ = qs[i]
            q = Quaternion((0.25 * a_.w + 0.5 * b_.w + 0.25 * c_.w, 0.25 * a_.x + 0.5 * b_.x + 0.25 * c_.x,
                            0.25 * a_.y + 0.5 * b_.y + 0.25 * c_.y, 0.25 * a_.z + 0.5 * b_.z + 0.25 * c_.z))
            q.normalize()
            out.append(q)
        data[n] = out
    for n in rest.order:
        pb = arm_obj.pose.bones[n]
        pb.rotation_mode = "QUATERNION"
        if n.startswith("prop.") or n == "root":
            continue
        qs, frs = data[n], frames
        if all(abs(q.w - 1) < 1e-7 for q in qs):
            if n.startswith(FACE_BONES):
                continue  # leave the face rig alone (its rest differs between rat.glb versions)
            qs, frs = qs[:1], frames[:1]
        dp = f'pose.bones["{n}"].rotation_quaternion'
        for c in range(4):
            fc = act.fcurve_ensure_for_datablock(arm_obj, dp, index=c, group_name=n)
            fc.keyframe_points.add(len(frs))
            co = []
            for f, q in zip(frs, qs):
                co += [f, q[c]]
            fc.keyframe_points.foreach_set("co", co)
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
            fc.update()
    dp = 'pose.bones["hips"].location'
    for c in range(3):
        fc = act.fcurve_ensure_for_datablock(arm_obj, dp, index=c, group_name="hips")
        fc.keyframe_points.add(len(frames))
        co = []
        for f, v in zip(frames, hips):
            co += [f, v[c]]
        fc.keyframe_points.foreach_set("co", co)
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.update()
    if belly is not None and rest.has("spine_02"):
        for bn, inv in (("spine_01", False), ("spine_02", True)):
            dp = f'pose.bones["{bn}"].scale'
            for ci in range(3):
                fc = act.fcurve_ensure_for_datablock(arm_obj, dp, index=ci, group_name=bn)
                fc.keyframe_points.add(len(frames))
                co = []
                for f, k in zip(frames, belly):
                    sc = (1 + 0.10 * k, 1 - 0.08 * k, 1 + 0.10 * k)[ci]  # bone-local: Y runs up the spine
                    co += [f, 1.0 / sc if inv else sc]
                fc.keyframe_points.foreach_set("co", co)
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
                fc.update()
    act.frame_range = (0, frames[-1])
    act.use_frame_range = True
    tr = arm_obj.animation_data.nla_tracks.new()
    tr.name = clip.name
    strip = tr.strips.new(clip.name, 0, act)
    strip.action_slot = slot
    arm_obj.animation_data.action = None
    return act


# ---------------------------------------------------------------------------------
# meta
# ---------------------------------------------------------------------------------
def contacts(clip):
    """Planted beat ranges per foot, from the solved feet: sole flat on the ground
    (heel and ball both within 0.6 mm of y=0) and not sliding (< 0.25 mm per sample)."""
    rest, poses = clip._rest, clip._poses
    tr = clip.meta.get("travel", [0.0, 0.0])
    # root travel (three.js x, z-forward) -> expected backward drift of a planted foot per sample
    drift = Vector((-tr[0], tr[1], 0.0)) * RIG["s_leg"] / (clip.beats * SPB)
    out = {}
    limbs = [("foot.L", "foot.L", "toe.L"), ("foot.R", "foot.R", "toe.R"), ("hand.L", "hand.L", "finger_2_01.L"), ("hand.R", "hand.R", "finger_2_01.R")]
    for s, a_b, b_b in limbs:
        if not rest.has(b_b):
            continue
        flags = []
        prev = None
        for p in poses:
            Dc, P = p.fk()
            ank = P[a_b]
            ball = P[b_b]
            ok = ball.z < rest.head(b_b).z + 0.0008 and ank.z < rest.head(a_b).z + 0.0008
            if prev is not None and (ball - prev - drift).length > 0.00025:
                ok = False
            prev = ball
            flags.append(ok)
        if clip.loop:
            flags[0] = flags[0] and flags[-1]
        ranges = []
        start = None
        for i, f in enumerate(flags):
            if f and start is None:
                start = i
            if (not f or i == len(flags) - 1) and start is not None:
                end = i if f else i - 1
                if end > start:
                    ranges.append([round(start / SPB, 3), round(end / SPB, 3)])
                start = None
        out[s] = ranges
    out["L"], out["R"] = out.get("foot.L", []), out.get("foot.R", [])  # v0.1 aliases (hind feet)
    return out


# Optional gain per face curve (e.g. if a rig's shape key is too strong).
FACE_GAIN = {}


def face_curves(clip):
    out = {}
    times = sample_times(clip)
    for k, cur in clip.face.items():
        g = FACE_GAIN.get(k, 1.0)
        out[k] = [round(max(0.0, min(1.0, cur(t) * g)), 3) for t in times]
    if "blink" in out:  # the rig has per-eye keys; drive both from a plain blink
        out.setdefault("blink_L", out["blink"])
        out.setdefault("blink_R", out["blink"])
    return out


def build_meta(clip):
    m = dict(clip.meta)
    m["beats"] = clip.beats
    m["loop"] = clip.loop
    m["duration"] = round(clip.beats * SEC_PER_BEAT, 6)
    m["samples_per_beat"] = SPB
    # metric fields follow the rig the clip was baked on (authored on rat v0)
    k = RIG["s_leg"]
    m["travel"] = [round(x * k, 5) for x in m.get("travel", [0, 0])]
    m["space"] = round(m.get("space", 0.06) * k, 5)
    # line_spacing / partner_offset are measured on the baked rig (meta_fn): already in rig metres
    m["rig_scale"] = {"arm": round(RIG["s_arm"], 4), "leg": round(RIG["s_leg"], 4)}
    m.setdefault("contacts", None)
    if not m.get("contacts"):
        m["contacts"] = contacts(clip)
    if clip.face:
        m["face"] = face_curves(clip)
    if clip.events:
        m["events"] = [dict(beat=b, name=n, **(d or {})) for b, n, d in clip.events]
    return m
