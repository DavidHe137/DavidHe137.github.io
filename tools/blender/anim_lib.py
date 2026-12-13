"""Shared authoring library for the animation track (SPEC §9).

Everything here runs inside Blender (`mathutils`), but the solver is pure math so the
same clip definitions drive any skeleton that honours the rig contract.

Key idea: **delta space ("D-space")**. Every bone rotation is authored as a rotation
expressed in armature-aligned axes, applied on top of the T-pose rest:

    armature_rot(bone) = D(root) · D(hips) · … · D(bone) · R_rest(bone)

so a delta never depends on bone roll. Basis rotation written to Blender is
R_rest⁻¹ · D · R_rest. The runtime retargeter in src/characters/rig.js uses the same
world-delta formulation, which is why clips authored on the proxy skeleton transfer to
the character track's rat.glb as long as both are T-poses facing forward.

Axis conventions (Blender space, character faces −Y, left is +X, up is +Z):
    euler (x, y, z) degrees, applied X then Y then Z in armature axes
    +x  flex forward (head/spine bow toward the front)
    +y  side-bend toward the character's left
    +z  turn toward the character's left
"""

import math
import bpy
from mathutils import Vector, Matrix, Quaternion, Euler

FPS = 30

# ---------------------------------------------------------------------------------
# Skeleton (proxy proportions; the real rig supplies its own rest data at bake time)
# name, parent, head, tail, roll-up axis (Z axis of the bone points this way)
# ---------------------------------------------------------------------------------
UP = (0, 0, 1)
FWD = (0, -1, 0)


def _sk():
    S = []
    add = lambda n, p, h, t, r=UP: S.append((n, p, h, t, r))
    add("root", None, (0, 0, 0), (0, 0.03, 0))
    add("hips", "root", (0, 0, 0.060), (0, 0, 0.074), FWD)
    add("spine_01", "hips", (0, 0, 0.074), (0, -0.001, 0.087), FWD)
    add("spine_02", "spine_01", (0, -0.001, 0.087), (0, -0.002, 0.099), FWD)
    add("chest", "spine_02", (0, -0.002, 0.099), (0, -0.003, 0.111), FWD)
    add("neck", "chest", (0, -0.003, 0.111), (0, -0.006, 0.121), FWD)
    add("head", "neck", (0, -0.006, 0.121), (0, -0.006, 0.160), FWD)
    add("jaw", "head", (0, -0.012, 0.128), (0, -0.042, 0.121))
    add("nose", "head", (0, -0.040, 0.135), (0, -0.058, 0.134))
    for s, x in (("L", 1), ("R", -1)):
        add(f"eye.{s}", "head", (0.015 * x, -0.024, 0.145), (0.015 * x, -0.034, 0.145))
        add(f"lid_upper.{s}", "head", (0.015 * x, -0.024, 0.145), (0.015 * x, -0.033, 0.149))
        add(f"lid_lower.{s}", "head", (0.015 * x, -0.024, 0.145), (0.015 * x, -0.033, 0.141))
        add(f"brow.{s}", "head", (0.014 * x, -0.026, 0.156), (0.014 * x, -0.034, 0.157))
        add(f"ear_01.{s}", "head", (0.018 * x, -0.002, 0.156), (0.027 * x, 0.0, 0.168), FWD)
        add(f"ear_02.{s}", f"ear_01.{s}", (0.027 * x, 0.0, 0.168), (0.034 * x, 0.002, 0.182), FWD)
        add(f"whiskers.{s}", "head", (0.007 * x, -0.050, 0.132), (0.022 * x, -0.050, 0.132))
        add(f"shoulder.{s}", "chest", (0.005 * x, -0.003, 0.108), (0.017 * x, -0.003, 0.108))
        add(f"upper_arm.{s}", f"shoulder.{s}", (0.017 * x, -0.003, 0.108), (0.037 * x, -0.003, 0.108))
        add(f"forearm.{s}", f"upper_arm.{s}", (0.037 * x, -0.003, 0.108), (0.056 * x, -0.003, 0.108))
        add(f"hand.{s}", f"forearm.{s}", (0.056 * x, -0.003, 0.108), (0.066 * x, -0.003, 0.108))
        for i, off in enumerate((-0.0045, -0.0015, 0.0015, 0.0045)):
            y = -0.003 + off
            add(f"finger_{i+1}_01.{s}", f"hand.{s}", (0.066 * x, y, 0.108), (0.072 * x, y, 0.108))
            add(f"finger_{i+1}_02.{s}", f"finger_{i+1}_01.{s}", (0.072 * x, y, 0.108), (0.077 * x, y, 0.108))
        add(f"prop.{s}", f"hand.{s}", (0.062 * x, -0.003, 0.1045), (0.062 * x, -0.013, 0.1045))
        add(f"thigh.{s}", "hips", (0.015 * x, 0.0, 0.060), (0.019 * x, -0.010, 0.036), FWD)
        add(f"shin.{s}", f"thigh.{s}", (0.019 * x, -0.010, 0.036), (0.020 * x, 0.002, 0.014), FWD)
        add(f"foot.{s}", f"shin.{s}", (0.020 * x, 0.002, 0.014), (0.020 * x, -0.022, 0.003))
        add(f"toe.{s}", f"foot.{s}", (0.020 * x, -0.022, 0.003), (0.020 * x, -0.034, 0.002))
    # tail: 14 bones, sloping back and down from the hips toward the ground
    p0, p1 = Vector((0, 0.010, 0.056)), Vector((0, 0.185, 0.006))
    prev = "hips"
    for i in range(14):
        a = p0.lerp(p1, i / 14)
        b = p0.lerp(p1, (i + 1) / 14)
        n = f"tail_{i+1:02d}"
        add(n, prev, tuple(a), tuple(b))
        prev = n
    return S


SKELETON = _sk()
TAIL = [f"tail_{i:02d}" for i in range(1, 15)]


def build_armature(name="rat_proxy"):
    arm = bpy.data.armatures.new(name)
    obj = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    ebs = {}
    for n, p, h, t, r in SKELETON:
        eb = arm.edit_bones.new(n)
        eb.head, eb.tail = Vector(h), Vector(t)
        eb.align_roll(Vector(r))
        if p:
            eb.parent = ebs[p]
            eb.use_connect = False
        eb.use_deform = not n.startswith("prop.") and n != "root"
        ebs[n] = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


# ---------------------------------------------------------------------------------
# Rest data + FK / IK in D-space
# ---------------------------------------------------------------------------------
class Rest:
    """Rest data read from an armature object (armature space, metres)."""

    def __init__(self, obj):
        self.obj = obj
        self.bones = {}
        self.order = []
        for b in obj.data.bones:
            ml = b.matrix_local
            self.bones[b.name] = dict(
                parent=b.parent.name if b.parent else None,
                head=ml.translation.copy(),
                tail=(ml @ Vector((0, b.length, 0))),
                q=ml.to_quaternion(),
            )
        seen = set()

        def visit(n):
            if n in seen:
                return
            p = self.bones[n]["parent"]
            if p:
                visit(p)
            seen.add(n)
            self.order.append(n)

        for n in self.bones:
            visit(n)

    def head(self, n):
        return self.bones[n]["head"].copy()

    def tail(self, n):
        return self.bones[n]["tail"].copy()

    def has(self, n):
        return n in self.bones


# canonical tool frame at zero rotation: local +Y = character forward (armature −Y),
# local +Z = up, local +X = character right. (Equals the proxy's prop-bone rest frame.)
TOOL_F0 = Quaternion((0, 0, 1), math.pi)


def E(x=0.0, y=0.0, z=0.0):
    """Euler degrees (armature axes) -> Quaternion."""
    return Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_quaternion()


def mirror_q(q):
    """Mirror a D-space rotation across the X=0 plane (left <-> right)."""
    return Quaternion((q.w, q.x, -q.y, -q.z))


def frame_from(y_dir, z_hint):
    y = y_dir.normalized()
    x = y.cross(z_hint)
    if x.length < 1e-8:
        x = y.orthogonal()
    x.normalize()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed()  # columns x, y, z


def rot_between_frames(y0, z0, y1, z1):
    F0 = frame_from(y0, z0)
    F1 = frame_from(y1, z1)
    return (F1 @ F0.transposed()).to_quaternion()


def two_bone(H, A, l1, l2, pole):
    """Returns knee/elbow position for a two-bone chain rooted at H reaching for A."""
    d_vec = A - H
    d = d_vec.length
    d = max(abs(l1 - l2) + 1e-5, min(d, (l1 + l2) * 0.9995))
    u = d_vec.normalized()
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    w = pole - u * pole.dot(u)
    if w.length < 1e-8:
        w = u.orthogonal()
    w.normalize()
    return H + u * a + w * h, H + u * d  # knee, reachable end


class Pose:
    """A solved pose: D rotation per bone and the hips offset (armature axes)."""

    def __init__(self, rest):
        self.rest = rest
        self.D = {n: Quaternion() for n in rest.order}
        self.hips_loc = Vector()
        self._cache = None

    def fk(self):
        """Accumulated D (Dc) and posed head position per bone."""
        R = self.rest
        Dc, P = {}, {}
        for n in R.order:
            b = R.bones[n]
            p = b["parent"]
            if p is None:
                Dc[n] = self.D[n].copy()
                P[n] = b["head"].copy()
            else:
                Dc[n] = Dc[p] @ self.D[n]
                P[n] = P[p] + Dc[p] @ (b["head"] - R.bones[p]["head"])
            if n == "hips":
                P[n] = P[n] + self.hips_loc
        self._cache = (Dc, P)
        return Dc, P

    def point(self, bone, rest_point):
        """Posed position of a point given in rest armature space, rigidly attached to bone."""
        Dc, P = self._cache or self.fk()
        return P[bone] + Dc[bone] @ (Vector(rest_point) - self.rest.bones[bone]["head"])

    def set_total(self, bone, Dtotal, Dc):
        p = self.rest.bones[bone]["parent"]
        self.D[bone] = Dc[p].inverted() @ Dtotal
        Dc[bone] = Dtotal

    def solve_chain(self, upper, lower, end, target, pole, Dc, P):
        """Two-bone IK in D-space. Writes D for upper/lower. Returns Dtotal of lower."""
        R = self.rest
        H = P[upper]
        v1 = R.head(lower) - R.head(upper)
        v2 = R.head(end) - R.head(lower)
        n_rest = v1.cross(v2)
        if n_rest.length < 1e-9:
            n_rest = Vector((1, 0, 0))
        K, Areach = two_bone(H, target, v1.length, v2.length, pole)
        d1, d2 = K - H, Areach - K
        n_t = d1.cross(d2)
        if n_t.length < 1e-9:
            n_t = n_rest
        # rest frame: y along segment, z along bend normal
        D1 = rot_between_frames(v1, n_rest, d1, n_t)
        D2 = rot_between_frames(v2, n_rest, d2, n_t)
        self.set_total(upper, D1, Dc)
        self.set_total(lower, D2, Dc)
        P[lower] = K
        P[end] = Areach
        return D2


# ---------------------------------------------------------------------------------
# Curves
# ---------------------------------------------------------------------------------
class Curve:
    """Piecewise cubic Hermite through keys with animator-style tangents.

    keys: list of (frame, value, mode) where value is float or tuple; mode is one of
      'auto'  clamped Catmull-Rom (no overshoot at extremes)
      'ease'  flat tangent (slow in and out)
      'lin'   linear in/out
      'fast'  tangent scaled x1.6 (snappy through-motion)
      'step'  hold until next key
      'hit'   broken tangent: arrive at speed, leave from rest (impacts, contacts)
    loop: length in frames (keys wrap), or None for a one-shot clip (clamped ends).
    """

    def __init__(self, keys, loop=None):
        keys = sorted(keys, key=lambda k: k[0])
        self.loop = loop
        if loop:
            # drop a duplicated end key (frame == loop) since it equals frame 0
            keys = [k for k in keys if k[0] < loop - 1e-6] if any(k[0] == 0 for k in keys) else keys
        self.f = [k[0] for k in keys]
        self.v = [tuple(k[1]) if isinstance(k[1], (tuple, list, Vector)) else (k[1],) for k in keys]
        self.m = [k[2] if len(k) > 2 else "auto" for k in keys]
        self.scalar = not isinstance(keys[0][1], (tuple, list, Vector))
        self.dim = len(self.v[0])
        self._tan()

    def _nb(self, i):
        n = len(self.f)
        if self.loop:
            ip, inx = (i - 1) % n, (i + 1) % n
            fp = self.f[ip] - (self.loop if i == 0 else 0)
            fn = self.f[inx] + (self.loop if i == n - 1 else 0)
            return ip, inx, fp, fn
        ip, inx = max(i - 1, 0), min(i + 1, n - 1)
        return ip, inx, self.f[ip], self.f[inx]

    def _tan(self):
        n = len(self.f)
        self.t = []
        for i in range(n):
            ip, inx, fp, fn = self._nb(i)
            tan = []
            for c in range(self.dim):
                v0, v1, v2 = self.v[ip][c], self.v[i][c], self.v[inx][c]
                mode = self.m[i]
                if mode == "hit":  # arrive fast, leave from rest: broken tangent (impact)
                    tan.append(("hit", 1.9 * (v1 - v0) / max(self.f[i] - fp, 1e-9)))
                    continue
                if mode in ("ease", "step") or n == 1:
                    tan.append(0.0)
                    continue
                if mode == "lin":
                    tan.append(None)
                    continue
                if fn - fp < 1e-9:
                    tan.append(0.0)
                    continue
                if (v1 - v0) * (v2 - v1) <= 0 and mode != "fast":  # local extremum -> clamp
                    tan.append(0.0)
                    continue
                m = (v2 - v0) / (fn - fp)
                # Fritsch–Carlson style limit against overshoot
                s0 = (v1 - v0) / max(self.f[i] - fp, 1e-9) if i != ip else 0
                s1 = (v2 - v1) / max(fn - self.f[i], 1e-9) if i != inx else 0
                lim = 3 * min(abs(s0), abs(s1)) if (s0 and s1) else abs(m)
                m = math.copysign(min(abs(m), lim), m)
                if mode == "fast":
                    m *= 1.6
                tan.append(m)
            self.t.append(tan)

    def __call__(self, fr):
        n = len(self.f)
        if n == 1:
            return self._out(self.v[0])
        if self.loop:
            fr = fr % self.loop
            # find segment (wrap)
            i = n - 1
            for j in range(n):
                if self.f[j] > fr:
                    i = j - 1
                    break
            if i < 0:
                i = n - 1
            j = (i + 1) % n
            f0 = self.f[i]
            f1 = self.f[j] if j > i else self.f[j] + self.loop
            if fr < f0:
                fr += self.loop
        else:
            if fr <= self.f[0]:
                return self._out(self.v[0])
            if fr >= self.f[-1]:
                return self._out(self.v[-1])
            i = max(k for k in range(n) if self.f[k] <= fr)
            j = i + 1
            f0, f1 = self.f[i], self.f[j]
        h = f1 - f0
        s = (fr - f0) / h if h > 0 else 0
        if self.m[i] == "step":
            return self._out(self.v[i])
        out = []
        for c in range(self.dim):
            p0, p1 = self.v[i][c], self.v[j][c]
            m0, m1 = self.t[i][c], self.t[j][c]
            if isinstance(m0, tuple):
                m0 = 0.0  # leaving an impact key: from rest
            if isinstance(m1, tuple):
                m1 = m1[1]  # arriving at an impact key: full speed
            lin = (p1 - p0) / h if h > 0 else 0
            m0 = lin if m0 is None else m0
            m1 = lin if m1 is None else m1
            s2, s3 = s * s, s * s * s
            out.append((2 * s3 - 3 * s2 + 1) * p0 + (s3 - 2 * s2 + s) * h * m0 + (-2 * s3 + 3 * s2) * p1 + (s3 - s2) * h * m1)
        return self._out(out)

    def _out(self, v):
        return v[0] if self.scalar else tuple(v)


# ---------------------------------------------------------------------------------
# Clip description and solving
# ---------------------------------------------------------------------------------
class Clip:
    """A clip is a set of channels; each channel is a Curve over frames.

    Channel names (all values in degrees / metres, Blender armature space):
      'hips.loc' (x,y,z) offset       '<bone>' (x,y,z) euler delta for FK bones
      'foot.L'  (x,y,z,yaw,roll,toe)  foot placement: (x,y,z) is the offset of the flat-foot
                ankle from its rest spot; roll>0 lifts the heel (pivot at ball), <0 lifts toe
      'knee.L'  (x,y,z) pole direction
      'arm.L'   (x,y,z) wrist target offset from rest (space per clip.arm_space['L'])
      'hand.L'  (x,y,z) euler of the hand in that space
      'handaim.L' (dx,dy,dz) paw direction (rest-agnostic): minimal arc from the rest paw axis
      'elbow.L' (x,y,z) pole direction
      'tool'    (x,y,z, rx,ry,rz) tool grip frame in root space; hands bound via clip.grips
      'curl.L'  (c1,c2,c3,c4) finger curl degrees;  'spread.L' scalar
      'tail'    (base_x, base_z, curve_x, curve_z, tip_x, tip_z)
      'face'    dict-like custom channels exported to extras (smile, sniff, mouth_open …)
      'aim.<bone>' (dx,dy,dz[, ux,uy,uz]) ABSOLUTE armature-space direction of the bone (+Y axis).
                Without the hint: minimal arc from the rest direction (roll-independent), so
                quadruped clips survive a new rest pose.
                Applied in hierarchy order after FK channels, before the limb IK.
    lags: {channel: frames} sample that channel late (overlapping action).
    """

    def __init__(self, name, length, loop=True):
        self.name = name
        self.length = length
        self.loop = loop
        self.ch = {}
        self.lags = {}
        self.arm_mode = {"L": "fk", "R": "fk"}
        self.arm_space = {"L": "chest", "R": "chest"}
        self.grips = {}  # side -> dict(offset=(x,y,z) in tool frame, roll=deg)
        self.legs = True
        self.events = []  # (frame, name, data)
        self.face = {}
        self.tail_lag = 1.2  # frames of lag added per tail segment
        self.extras = {}
        self.tool_side = None  # which prop bone the tool is parented to at runtime
        self.tool_name = None

    def key(self, channel, keys):
        self.ch[channel] = Curve(keys, self.length if self.loop else None)

    def poses(self, frames_poses):
        """frames_poses: list of (frame, {channel: value}, mode). Channels missing at a
        frame are simply not keyed there."""
        acc = {}
        for item in frames_poses:
            fr, pd = item[0], item[1]
            mode = item[2] if len(item) > 2 else "auto"
            for c, v in pd.items():
                if isinstance(v, tuple) and len(v) == 2 and isinstance(v[1], str):
                    v, m = v
                else:
                    m = mode
                acc.setdefault(c, []).append((fr, v, m))
        for c, keys in acc.items():
            if c.startswith("face."):
                self.face[c[5:]] = Curve(keys, self.length if self.loop else None)
            else:
                self.key(c, keys)

    def fn(self, channel, f):
        """Channel driven by any callable frame -> value (e.g. composed sub-curves)."""
        self.ch[channel] = f

    def get(self, c, fr, default=None):
        cur = self.ch.get(c)
        if cur is None:
            return default
        lag = self.lags.get(c, 0.0)
        f = fr - lag
        if not self.loop:
            f = max(f, 0)
        return cur(f)


def _vec(v, n=3):
    v = tuple(v) + (0.0,) * (n - len(v))
    return v


def solve_frame(clip, rest, fr):
    """Evaluate all channels at frame fr and return a Pose."""
    pose = Pose(rest)
    D = pose.D
    g = clip.get
    # FK bones (any channel named after an existing bone)
    for n in rest.order:
        if n.startswith("foot.") or (n.startswith("hand.") and clip.arm_mode.get(n[-1]) != "fk"):
            continue  # control channels with the same names as bones
        v = g(n, fr)
        if v is not None:
            D[n] = E(*_vec(v))
    hl = g("hips.loc", fr)
    if hl is not None:
        pose.hips_loc = Vector(_vec(hl))
    # tail
    tv = g("tail", fr)
    if tv is not None and rest.has("tail_01"):
        tails = [t for t in TAIL if rest.has(t)]
        nT = len(tails)
        for i, tn in enumerate(tails):
            ftv = g("tail", fr - clip.tail_lag * i) if clip.loop or fr - clip.tail_lag * i > 0 else tv
            bx, bz, cx, cz, tx, tz = _vec(ftv, 6)
            if i == 0:
                D[tn] = E(bx, 0, bz)
            else:
                k = i / (nT - 1)
                tip = max(0.0, (k - 0.55) / 0.45)
                D[tn] = E(cx / (nT - 1) + tx * tip / 3.0, 0, cz / (nT - 1) + tz * tip / 3.0)
    # absolute aims (rest-agnostic posture)
    aims = [n for n in rest.order if ("aim." + n) in clip.ch]
    if aims:
        Dc, P = pose.fk()
        for n in aims:
            a = _vec(g("aim." + n, fr), 6)
            b = rest.bones[n]
            ref = AIM_REF.get(n)
            y0 = ((rest.head(ref) if ref and rest.has(ref) else b["tail"]) - b["head"]).normalized()
            z0 = b["q"] @ Vector((0, 0, 1))
            y1 = Vector(a[:3]).normalized()
            if Vector(a[3:6]).length > 1e-6:  # explicit frame: bone +Z toward the hint
                Dt = rot_between_frames(y0, z0, y1, Vector(a[3:6]))
            else:  # minimal arc from the rest direction (no twist): roll-independent
                Dt = y0.rotation_difference(y1)
            pose.set_total(n, Dt, Dc)
            Dc, P = pose.fk()
    Dc, P = pose.fk()

    # legs (IK, root space). Foot ground contact computed from rest foot geometry.
    if clip.legs:
        for s in ("L", "R"):
            fv = g(f"foot.{s}", fr)
            if fv is None or not rest.has(f"thigh.{s}"):
                continue
            x, y, z, yaw, roll, toe = _vec(fv, 6)
            ankle_r = rest.head(f"foot.{s}")
            ball_r = rest.head(f"toe.{s}")
            heel_r = Vector((ankle_r.x, ankle_r.y + 0.35 * (ankle_r - ball_r).length, 0.0))
            Ryaw = E(0, 0, yaw)
            Rroll = E(roll, 0, 0)
            base = Vector((x, y, z))
            # planted (flat) positions with yaw about the rest ankle's ground projection
            gp = Vector((ankle_r.x, ankle_r.y, 0.0))
            ank_flat = gp + Ryaw @ (ankle_r - gp) + base
            pivot_r = ball_r if roll > 0 else heel_r
            pivot_r = Vector((pivot_r.x, pivot_r.y, 0.0 if roll <= 0 else ball_r.z * 0.4))
            pivot = gp + Ryaw @ (pivot_r - gp) + base
            Rf = Ryaw @ Rroll
            ankle = pivot + Rf @ (Ryaw.inverted() @ (ank_flat - pivot))
            pole = Vector(_vec(g(f"knee.{s}", fr, (0.15 * (1 if s == "L" else -1), -1, 0.15))))
            pole = Ryaw @ pole
            pose.solve_chain(f"thigh.{s}", f"shin.{s}", f"foot.{s}", ankle, pole, Dc, P)
            pose.set_total(f"foot.{s}", Rf, Dc)
            if rest.has(f"toe.{s}"):
                Dt = (Ryaw if roll > 0 else Rf) @ E(-toe, 0, 0)
                pose.set_total(f"toe.{s}", Dt, Dc)
        Dc, P = pose.fk()

    # tool (two-handed or single grip) -> hand targets
    tool = g("tool", fr)
    tool_frame = None
    if tool is not None:
        t = _vec(tool, 6)
        tool_frame = (Vector(t[:3]), E(*t[3:6]))
    pose.tool = tool_frame

    for s in ("L", "R"):
        if not rest.has(f"upper_arm.{s}"):
            continue
        sign = 1 if s == "L" else -1
        mode = clip.arm_mode[s]
        Dsh = Dc[f"shoulder.{s}"]
        if mode == "fk":
            continue
        # free IK target (used for "ik" arms and as the blend target of "grip" arms)
        av = Vector(_vec(g(f"arm.{s}", fr, (0, 0, 0))))
        hv = _vec(g(f"hand.{s}", fr, (0, 0, 0)))
        wrist_rest = rest.head(f"hand.{s}") + av
        Dl = E(*hv)
        ha = g(f"handaim.{s}", fr)
        if ha is not None:  # rest-agnostic paw direction (root space), then hand.<s> euler on top
            hb = rest.bones[f"hand.{s}"]
            Dl = E(*hv) @ (hb["tail"] - hb["head"]).normalized().rotation_difference(Vector(_vec(ha)).normalized())
        if clip.arm_space[s] == "chest":
            wrist = pose.point("chest", wrist_rest)
            Dhand = Dc["chest"] @ Dl
        else:
            wrist = wrist_rest
            Dhand = Dl
        if mode == "grip" and tool_frame is not None:
            gr = clip.grips[s]
            tp, tq = tool_frame
            off = Vector(_vec(g(f"grip.{s}", fr, gr.get("offset", (0, 0, 0)))))
            gq = tq @ Quaternion(Vector((0, 1, 0)), math.radians(gr.get("roll", 0)))
            gpos = tp + tq @ off
            prop_off = rest.head(f"prop.{s}") - rest.head(f"hand.{s}")
            gw = g(f"gripw.{s}", fr, 1.0)
            # the tool frame is absolute (identity = +Y forward... i.e. F0); whatever the prop
            # bone's rest orientation on this skeleton, pick the hand delta that lines it up
            gD = gq @ TOOL_F0 @ rest.bones[f"prop.{s}"]["q"].inverted()
            gwrist = gpos - gD @ prop_off  # prop bone has identity D: its D_total is the hand's
            gq = gD
            if gw >= 0.999 or clip.ch.get(f"arm.{s}") is None:
                wrist, Dhand = gwrist, gq
            else:
                gw = max(0.0, gw)
                wrist = wrist.lerp(gwrist, gw)
                Dhand = Dhand.slerp(gq, gw)
        pole = Vector(_vec(g(f"elbow.{s}", fr, (0.3 * sign, 0.6, -1.0))))
        pose.solve_chain(f"upper_arm.{s}", f"forearm.{s}", f"hand.{s}", wrist, pole, Dc, P)
        pose.set_total(f"hand.{s}", Dhand, Dc)

    # fingers (curl in hand-local D, applied as delta on hand)
    for s in ("L", "R"):
        sign = 1 if s == "L" else -1
        cv = g(f"curl.{s}", fr)
        spr = g(f"spread.{s}", fr, 0.0)
        if cv is None:
            continue
        cv = _vec(cv, 4) if not isinstance(cv, (int, float)) else (cv,) * 4
        for i in range(4):
            n1, n2 = f"finger_{i+1}_01.{s}", f"finger_{i+1}_02.{s}"
            if not rest.has(n1):
                continue
            c = cv[i]
            sp = spr * (i - 1.5) / 1.5
            # curl about armature Y at rest for left fingers (+X), mirrored for right
            D[n1] = E(0, c * 0.55 * sign, -sp * sign)
            if rest.has(n2):
                D[n2] = E(0, c * 0.75 * sign, 0)
    pose._cache = None
    return pose


# ---------------------------------------------------------------------------------
# Baking into Blender actions + export
# ---------------------------------------------------------------------------------
STATIC_OK = {"root"}


# aim.<bone> measures this landmark direction instead of the bone axis (rigs differ in which
# way a head bone points; the muzzle direction head -> nose is what the animator means)
AIM_REF = {"hips": "spine_01", "spine_01": "spine_02", "spine_02": "chest", "chest": "neck", "neck": "head", "head": "nose"}
AIM_REF.update({f"tail_{i:02d}": f"tail_{i+1:02d}" for i in range(1, 14)})
# (rat v2's hips bone points BACKWARD toward the tail; the joint-to-child direction is what an
#  animator means by "the pelvis points along the spine", whatever way the bone was drawn)

# the armature being baked (set by anim_build before clip builders run), so builders can
# measure limbs/heights instead of hard-coding proportions (§20b: the rig is changing)
CURRENT_REST = None


def bake(clip, arm_obj, step=1):
    rest = Rest(arm_obj)
    if arm_obj.animation_data is None:
        arm_obj.animation_data_create()
    act = bpy.data.actions.new(clip.name)
    act.use_fake_user = True
    slot = act.slots.new(id_type="OBJECT", name=arm_obj.name)
    arm_obj.animation_data.action = act
    arm_obj.animation_data.action_slot = slot
    nfr = clip.length + (0 if clip.loop else 1)
    frames = list(range(0, nfr + (1 if clip.loop else 0), step))
    data = {n: [] for n in rest.order}
    hips = []
    tool_rel = []
    for fr in frames:
        p = solve_frame(clip, rest, fr)
        if getattr(p, "tool", None) is not None and clip.tool_side:
            Dc, P = p.fk()
            pn = f"prop.{clip.tool_side}"
            Rr = rest.bones[pn]["q"]
            mq = Dc[pn] @ Rr
            tp, tq = p.tool
            rq = mq.inverted() @ (tq @ TOOL_F0)
            rp = mq.inverted() @ (tp - P[pn])
            tool_rel.append([round(x, 5) for x in (*rp, rq.x, rq.y, rq.z, rq.w)])
        for n in rest.order:
            qr = rest.bones[n]["q"]
            data[n].append(qr.inverted() @ p.D[n] @ qr)
        hq = rest.bones["hips"]["q"]
        hips.append(hq.inverted() @ p.hips_loc)
    # keep quaternion continuity
    for n, qs in data.items():
        for i in range(1, len(qs)):
            if qs[i].dot(qs[i - 1]) < 0:
                qs[i].negate()
    for n in rest.order:
        pb = arm_obj.pose.bones[n]
        pb.rotation_mode = "QUATERNION"
        if n.startswith("prop.") or n in STATIC_OK:
            continue
        qs = data[n]
        if all(abs(q.w - 1) < 1e-7 for q in qs) and not n.startswith("tail"):
            # untouched bone: still key one frame so the clip fully defines the pose
            qs = qs[:1]
            frs = frames[:1]
        else:
            frs = frames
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
    if tool_rel:
        clip.extras["tool"] = dict(side=clip.tool_side, name=clip.tool_name, frames=tool_rel)
    act.frame_range = (0, frames[-1])
    act.use_frame_range = True
    # stash on an NLA track so the exporter sees every action
    tr = arm_obj.animation_data.nla_tracks.new()
    tr.name = clip.name
    strip = tr.strips.new(clip.name, 0, act)
    strip.action_slot = slot
    arm_obj.animation_data.action = None
    return act


def face_extras(clip, step=1):
    out = {}
    nfr = clip.length + 1
    for k, cur in clip.face.items():
        vals = []
        for fr in range(0, nfr, step):
            vals.append(round(max(0.0, min(1.0, cur(fr))), 4))
        out[k] = vals
    return out


def ensure_dir(path):
    import os

    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
