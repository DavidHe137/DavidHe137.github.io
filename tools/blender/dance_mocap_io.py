"""Mocap readers -> one canonical human motion (numpy only; runs in Blender or python3 -I).

Readers: CMU ASF/AMC, BVH (Bandai Namco), AIST++ SMPL pickles (restricted unpickler: only
numpy array reconstruction is allowed, nothing else can be imported or called).

Canonical motion (`Canon`), in the rat armature's axes (Blender: +X = character left,
-Y = forward, +Z = up), metres:
    fps, names (canonical joint names, §9 bone names), G[F,J,3,3] global segment rotations,
    P[F,J,3] joint (segment head) positions, T[F,J,3] segment tail positions,
    RT[J,3,3] the "T-pose rest" of each segment, so that the armature-space delta over
    rest ("D-space", same convention as the animation track) is D = G @ RT^-1.
"""
import os
import pickle
import re

import numpy as np

# canonical joints (rat §9 names) in parent-first order
CANON = [
    "hips", "spine_01", "spine_02", "chest", "neck", "head",
    "shoulder.L", "upper_arm.L", "forearm.L", "hand.L",
    "shoulder.R", "upper_arm.R", "forearm.R", "hand.R",
    "thigh.L", "shin.L", "foot.L", "toe.L",
    "thigh.R", "shin.R", "foot.R", "toe.R",
]

# Y-up, character facing +Z, left = +X  ->  Blender armature (left +X, forward -Y, up +Z)
YUP_TO_ARM = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)


# ----------------------------------------------------------------------------------
# small rotation helpers (3x3 matrices, column vectors)
# ----------------------------------------------------------------------------------
def rx(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


AX = {"X": rx, "Y": ry, "Z": rz}


def rx_v(a):
    """vectorised rx over an array of angles -> [...,3,3]"""
    c, s = np.cos(a), np.sin(a)
    o, z = np.ones_like(a), np.zeros_like(a)
    return np.stack([np.stack([o, z, z], -1), np.stack([z, c, -s], -1), np.stack([z, s, c], -1)], -2)


def ry_v(a):
    c, s = np.cos(a), np.sin(a)
    o, z = np.ones_like(a), np.zeros_like(a)
    return np.stack([np.stack([c, z, s], -1), np.stack([z, o, z], -1), np.stack([-s, z, c], -1)], -2)


def rz_v(a):
    c, s = np.cos(a), np.sin(a)
    o, z = np.ones_like(a), np.zeros_like(a)
    return np.stack([np.stack([c, -s, z], -1), np.stack([s, c, z], -1), np.stack([z, z, o], -1)], -2)


AXV = {"X": rx_v, "Y": ry_v, "Z": rz_v}


def axis_angle_v(aa):
    """[...,3] axis-angle -> [...,3,3] (Rodrigues)"""
    th = np.linalg.norm(aa, axis=-1, keepdims=True)
    k = aa / np.maximum(th, 1e-12)
    kx, ky, kz = k[..., 0], k[..., 1], k[..., 2]
    z = np.zeros_like(kx)
    K = np.stack([np.stack([z, -kz, ky], -1), np.stack([kz, z, -kx], -1), np.stack([-ky, kx, z], -1)], -2)
    th = th[..., None]
    I = np.eye(3)
    return I + np.sin(th) * K + (1 - np.cos(th)) * (K @ K)


def rot_between(a, b):
    """minimal rotation taking unit-ish vector a onto b"""
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(np.dot(a, b))
    if c < -0.999999:
        p = np.cross(a, [1, 0, 0])
        if np.linalg.norm(p) < 1e-6:
            p = np.cross(a, [0, 1, 0])
        return axis_angle_v(p / np.linalg.norm(p) * np.pi)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K * (1 / (1 + c))


def orthonormalize(M):
    u, _, vt = np.linalg.svd(M)
    R = u @ vt
    if np.linalg.det(R) < 0:
        u[:, -1] *= -1
        R = u @ vt
    return R


# ----------------------------------------------------------------------------------
# generic skeleton motion: per joint global rotation + head/tail positions
# ----------------------------------------------------------------------------------
class Raw:
    def __init__(self, fps, names, G, P, T):
        self.fps, self.names, self.G, self.P, self.T = fps, names, G, P, T

    def idx(self, n):
        return self.names.index(n)


# ---------------------------- CMU ASF / AMC ---------------------------------------
def read_asf(path):
    txt = open(path).read()
    units = float(re.search(r"length\s+([\d.]+)", txt).group(1))
    scale = (1.0 / units) * 0.0254  # ASF length units -> inches -> metres
    bones = {}
    for blk in re.findall(r"begin(.*?)end", txt.split(":bonedata")[1].split(":hierarchy")[0], re.S):
        d = {}
        for line in blk.strip().splitlines():
            p = line.split()
            if not p:
                continue
            if p[0] == "name":
                d["name"] = p[1]
            elif p[0] == "direction":
                d["dir"] = np.array([float(x) for x in p[1:4]])
            elif p[0] == "length":
                d["len"] = float(p[1]) * scale
            elif p[0] == "axis":
                d["axis"] = [float(x) for x in p[1:4]]
                d["axis_order"] = p[4]
            elif p[0] == "dof":
                d["dof"] = p[1:]
        d.setdefault("dof", [])
        bones[d["name"]] = d
    hier = txt.split(":hierarchy")[1]
    parent = {}
    for line in hier.split("begin")[1].split("end")[0].strip().splitlines():
        p = line.split()
        for c in p[1:]:
            parent[c] = p[0]
    root_order = re.search(r":root.*?order\s+([^\n]+)", txt, re.S).group(1).split()
    return dict(bones=bones, parent=parent, root_order=root_order, scale=scale)


def read_amc(asf, path, fps=120):
    lines = open(path).read().splitlines()
    frames = []
    cur = None
    for line in lines:
        if not line or line[0] in "#:":
            continue
        p = line.split()
        if len(p) == 1 and p[0].isdigit():
            cur = {}
            frames.append(cur)
            continue
        if cur is not None:
            cur[p[0]] = [float(x) for x in p[1:]]
    F = len(frames)
    bones, parent = asf["bones"], asf["parent"]
    # parent-first order
    order = ["root"]
    i = 0
    while i < len(order):
        order += [c for c, pp in parent.items() if pp == order[i]]
        i += 1
    names = order
    J = len(names)
    G = np.zeros((F, J, 3, 3))
    P = np.zeros((F, J, 3))
    T = np.zeros((F, J, 3))
    deg = np.pi / 180
    # root
    ro = asf["root_order"]
    vals = np.array([f["root"] for f in frames])
    tr = np.zeros((F, 3))
    Rr = np.tile(np.eye(3), (F, 1, 1))
    rot_axes = []
    for k, ch in enumerate(ro):
        if ch.startswith("T"):
            tr[:, "XYZ".index(ch[1])] = vals[:, k]
        else:
            rot_axes.append((ch[1], vals[:, k] * deg))
    # sxyz convention: M = Rz Ry Rx for "RX RY RZ"
    for ax, a in rot_axes:
        Rr = AXV[ax](a) @ Rr
    G[:, 0] = Rr
    P[:, 0] = tr * asf["scale"]
    T[:, 0] = P[:, 0]
    for j in range(1, J):
        n = names[j]
        b = bones[n]
        pj = names.index(parent[n])
        C = np.eye(3)
        for ax, a in zip(b["axis_order"], b["axis"]):
            C = AX[ax](a * deg) @ C
        M = np.tile(np.eye(3), (F, 1, 1))
        if b["dof"]:
            v = np.array([f.get(n, [0] * len(b["dof"])) for f in frames])
            ang = {"rx": 0, "ry": 0, "rz": 0}
            for k, d in enumerate(b["dof"]):
                ang[d] = v[:, k] * deg
            M = rz_v(np.broadcast_to(ang["rz"], (F,)) * 1.0) @ ry_v(np.broadcast_to(ang["ry"], (F,)) * 1.0) @ rx_v(np.broadcast_to(ang["rx"], (F,)) * 1.0)
        L = C @ M @ C.T
        G[:, j] = G[:, pj] @ L
        P[:, j] = T[:, pj]
        T[:, j] = P[:, j] + (G[:, j] @ (b["dir"] * b["len"]))
    return Raw(fps, names, G, P, T)


CMU_MAP = {
    "hips": "root", "spine_01": "lowerback", "spine_02": "upperback", "chest": "thorax",
    "neck": "lowerneck", "head": "head",
    "shoulder.L": "lclavicle", "upper_arm.L": "lhumerus", "forearm.L": "lradius", "hand.L": "lwrist",
    "shoulder.R": "rclavicle", "upper_arm.R": "rhumerus", "forearm.R": "rradius", "hand.R": "rwrist",
    "thigh.L": "lfemur", "shin.L": "ltibia", "foot.L": "lfoot", "toe.L": "ltoes",
    "thigh.R": "rfemur", "shin.R": "rtibia", "foot.R": "rfoot", "toe.R": "rtoes",
}


# ---------------------------------- BVH -------------------------------------------
def read_bvh(path, scale=0.01):
    txt = open(path).read()
    head, motion = txt.split("MOTION")
    names, parents, offsets, chans = [], [], [], []
    stack = []
    last = None
    for line in head.splitlines():
        p = line.split()
        if not p:
            continue
        if p[0] in ("ROOT", "JOINT"):
            names.append(p[1])
            parents.append(stack[-1] if stack else -1)
            offsets.append(None)
            chans.append([])
            last = len(names) - 1
        elif p[0] == "End":
            names.append(names[stack[-1]] + "_end")
            parents.append(stack[-1])
            offsets.append(None)
            chans.append([])
            last = len(names) - 1
        elif p[0] == "{":
            stack.append(last)
        elif p[0] == "}":
            stack.pop()
        elif p[0] == "OFFSET":
            offsets[last] = np.array([float(x) for x in p[1:4]]) * scale
        elif p[0] == "CHANNELS":
            chans[last] = p[2:]
    ml = motion.strip().splitlines()
    ft = float(ml[1].split(":")[1])
    data = np.array([[float(x) for x in l.split()] for l in ml[2:] if l.strip()])
    F, J = len(data), len(names)
    G = np.zeros((F, J, 3, 3))
    P = np.zeros((F, J, 3))
    col = 0
    for j in range(J):
        R = np.tile(np.eye(3), (F, 1, 1))
        t = np.tile(offsets[j], (F, 1))
        for ch in chans[j]:
            v = data[:, col]
            col += 1
            if ch.endswith("position"):
                t[:, "XYZ".index(ch[0])] = v * scale
            else:
                R = R @ AXV[ch[0]](v * np.pi / 180)
        pj = parents[j]
        if pj < 0:
            G[:, j] = R
            P[:, j] = t
        else:
            G[:, j] = G[:, pj] @ R
            P[:, j] = P[:, pj] + (G[:, pj] @ t[..., None])[..., 0]
    # tails = first child head
    T = P.copy()
    for j in range(J):
        kids = [k for k in range(J) if parents[k] == j]
        if kids:
            T[:, j] = P[:, kids[0]]
    return Raw(1.0 / ft, names, G, P, T)


BANDAI_MAP = {
    "hips": "Hips", "spine_01": "Spine", "spine_02": ("Spine", "Chest"), "chest": "Chest",
    "neck": "Neck", "head": "Head",
    "shoulder.L": "Shoulder_L", "upper_arm.L": "UpperArm_L", "forearm.L": "LowerArm_L", "hand.L": "Hand_L",
    "shoulder.R": "Shoulder_R", "upper_arm.R": "UpperArm_R", "forearm.R": "LowerArm_R", "hand.R": "Hand_R",
    "thigh.L": "UpperLeg_L", "shin.L": "LowerLeg_L", "foot.L": "Foot_L", "toe.L": "Toes_L",
    "thigh.R": "UpperLeg_R", "shin.R": "LowerLeg_R", "foot.R": "Foot_R", "toe.R": "Toes_R",
}


# ---------------------------------- AIST++ / SMPL ---------------------------------
class _SafeUnpickler(pickle.Unpickler):
    OK = {("numpy.core.multiarray", "_reconstruct"), ("numpy._core.multiarray", "_reconstruct"),
          ("numpy", "ndarray"), ("numpy", "dtype"), ("numpy.core.multiarray", "scalar"),
          ("numpy._core.multiarray", "scalar")}

    def find_class(self, module, name):
        if (module, name) in self.OK:
            mod = "numpy._core.multiarray" if module.startswith("numpy") and "multiarray" in module else module
            import importlib
            return getattr(importlib.import_module(mod), name)
        raise pickle.UnpicklingError(f"blocked {module}.{name}")


def load_pkl(path):
    with open(path, "rb") as f:
        return _SafeUnpickler(f).load()


SMPL_NAMES = ["pelvis", "l_hip", "r_hip", "spine1", "l_knee", "r_knee", "spine2", "l_ankle", "r_ankle",
              "spine3", "l_foot", "r_foot", "neck", "l_collar", "r_collar", "head", "l_shoulder",
              "r_shoulder", "l_elbow", "r_elbow", "l_wrist", "r_wrist", "l_hand", "r_hand"]
SMPL_PARENTS = [-1, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9, 12, 13, 14, 16, 17, 18, 19, 20, 21]
# approximate neutral SMPL rest joint offsets from parent (metres, Y-up, facing +Z, left +X)
SMPL_OFFS = np.array([
    [0, 0.93, 0], [0.07, -0.09, -0.01], [-0.07, -0.09, -0.01], [0, 0.11, -0.02],
    [0.035, -0.38, 0.0], [-0.035, -0.38, 0.0], [0, 0.135, 0.01], [-0.01, -0.40, -0.04],
    [0.01, -0.40, -0.04], [0, 0.055, 0.0], [0.02, -0.055, 0.12], [-0.02, -0.055, 0.12],
    [0, 0.21, -0.03], [0.08, 0.115, -0.02], [-0.08, 0.115, -0.02], [0, 0.09, 0.05],
    [0.12, 0.03, -0.01], [-0.12, 0.03, -0.01], [0.26, 0, -0.02], [-0.26, 0, -0.02],
    [0.25, 0, 0], [-0.25, 0, 0], [0.08, 0, 0], [-0.08, 0, 0]], float)
SMPL_CHILD = {0: 3, 1: 4, 2: 5, 3: 6, 4: 7, 5: 8, 6: 9, 7: 10, 8: 11, 9: 12, 12: 15, 13: 16, 14: 17,
              16: 18, 17: 19, 18: 20, 19: 21, 20: 22, 21: 23}


def read_aist(path):
    d = load_pkl(path)
    poses = np.asarray(d["smpl_poses"], float).reshape(-1, 24, 3)
    trans = np.asarray(d["smpl_trans"], float) / float(np.asarray(d["smpl_scaling"]).reshape(-1)[0])
    F = len(poses)
    Lr = axis_angle_v(poses)
    G = np.zeros((F, 24, 3, 3))
    P = np.zeros((F, 24, 3))
    for j in range(24):
        pj = SMPL_PARENTS[j]
        if pj < 0:
            G[:, j] = Lr[:, j]
            P[:, j] = trans
        else:
            G[:, j] = G[:, pj] @ Lr[:, j]
            P[:, j] = P[:, pj] + (G[:, pj] @ SMPL_OFFS[j])
    T = P.copy()
    for j, c in SMPL_CHILD.items():
        T[:, j] = P[:, c]
    for j in (10, 11, 15, 22, 23):  # end segments: extend along own rest offset direction
        T[:, j] = P[:, j] + (G[:, j] @ (SMPL_OFFS[j] * 0.5))
    # put the feet on the floor (trans is the pelvis root, floor is arbitrary)
    return Raw(60.0, list(SMPL_NAMES), G, P, T)


SMPL_MAP = {
    "hips": "pelvis", "spine_01": "spine1", "spine_02": "spine2", "chest": "spine3",
    "neck": "neck", "head": "head",
    "shoulder.L": "l_collar", "upper_arm.L": "l_shoulder", "forearm.L": "l_elbow", "hand.L": "l_wrist",
    "shoulder.R": "r_collar", "upper_arm.R": "r_shoulder", "forearm.R": "r_elbow", "hand.R": "r_wrist",
    "thigh.L": "l_hip", "shin.L": "l_knee", "foot.L": "l_ankle", "toe.L": "l_foot",
    "thigh.R": "r_hip", "shin.R": "r_knee", "foot.R": "r_ankle", "toe.R": "r_foot",
}


# ----------------------------------------------------------------------------------
# canonicalisation
# ----------------------------------------------------------------------------------
class Canon:
    def __init__(self, fps, G, P, T, RT, source):
        self.fps, self.G, self.P, self.T, self.RT, self.source = fps, G, P, T, RT, source
        self.names = list(CANON)

    def i(self, n):
        return self.names.index(n)

    def D(self):
        return self.G @ np.swapaxes(self.RT, -1, -2)[None]

    def slice(self, a, b):
        return Canon(self.fps, self.G[a:b], self.P[a:b], self.T[a:b], self.RT, self.source)


def _slerp_rot(A, B, w):
    """blend rotation matrices (per frame) by w via log map"""
    R = np.swapaxes(A, -1, -2) @ B
    # rotation matrix -> axis-angle
    cos = np.clip((np.trace(R, axis1=-2, axis2=-1) - 1) / 2, -1, 1)
    th = np.arccos(cos)
    v = np.stack([R[..., 2, 1] - R[..., 1, 2], R[..., 0, 2] - R[..., 2, 0], R[..., 1, 0] - R[..., 0, 1]], -1)
    s = np.sin(th)[..., None]
    ax = v / np.maximum(2 * s, 1e-9)
    return A @ axis_angle_v(ax * (th[..., None] * w))


def to_canon(raw, mapping, yup=True, ref_frame=None, canon_dirs=None, source=""):
    """Map a raw skeleton onto the canonical joints, in armature axes.

    canon_dirs: {name: unit vector} T-pose segment directions (the rat's rest directions).
    The T-pose rest of each segment is the reference-frame rotation (rest, or a neutral
    frame) swung so its segment points along canon_dirs; twist is kept from the reference.
    """
    F = raw.G.shape[0]
    A = YUP_TO_ARM if yup else np.eye(3)
    G = np.zeros((F, len(CANON), 3, 3))
    P = np.zeros((F, len(CANON), 3))
    T = np.zeros((F, len(CANON), 3))
    for k, n in enumerate(CANON):
        m = mapping[n]
        if isinstance(m, tuple):
            a, b = raw.idx(m[0]), raw.idx(m[1])
            G[:, k] = _slerp_rot(raw.G[:, a], raw.G[:, b], 0.5)
            P[:, k] = 0.5 * (raw.T[:, a] + raw.P[:, a])
            T[:, k] = raw.P[:, b]
        else:
            j = raw.idx(m)
            G[:, k] = raw.G[:, j]
            P[:, k] = raw.P[:, j]
            T[:, k] = raw.T[:, j]
    G = A @ G @ A.T
    P = P @ A.T
    T = T @ A.T
    # hips segment: direction = up the spine
    T[:, 0] = P[:, CANON.index("chest")]
    # source rest (all local rotations zero) is world-aligned: G_rest = I in armature axes too
    Gref = np.tile(np.eye(3), (len(CANON), 1, 1))
    RT = np.zeros((len(CANON), 3, 3))
    rf = 0 if ref_frame is None else ref_frame
    for k, n in enumerate(CANON):
        Gr = G[rf, k] if ref_frame is not None else Gref[k]
        if ref_frame is None:
            # segment direction at rest = G_rest(=I in world) applied to local dir, which we
            # recover from frame rf: local = G^-1 (T-P)
            loc = G[rf, k].T @ (T[rf, k] - P[rf, k])
            d0 = Gr @ loc
        else:
            d0 = T[rf, k] - P[rf, k]
        if n != "hips" and canon_dirs is not None and n in canon_dirs and np.linalg.norm(d0) > 1e-6:
            S = rot_between(d0, np.asarray(canon_dirs[n], float))
        else:
            S = np.eye(3)
        RT[k] = S @ Gr
    return Canon(raw.fps, G, P, T, RT, source)


def load_any(path, canon_dirs, ref_frame=None):
    """path: .amc (needs the subject .asf next to it), .bvh, .pkl"""
    base = os.path.basename(path)
    if path.endswith(".amc"):
        subj = base.split("_")[0]
        asf = read_asf(os.path.join(os.path.dirname(path), subj + ".asf"))
        fps = 60 if subj in ("60", "61") else 120
        raw = read_amc(asf, path, fps)
        return to_canon(raw, CMU_MAP, True, None, canon_dirs, f"cmu:{base[:-4]}")
    if path.endswith(".bvh"):
        raw = read_bvh(path)
        return to_canon(raw, BANDAI_MAP, True, 0 if ref_frame is None else ref_frame, canon_dirs,
                        "bandai:" + base[:-4])
    if path.endswith(".pkl"):
        raw = read_aist(path)
        return to_canon(raw, SMPL_MAP, True, None, canon_dirs, "aist:" + base[:-4])
    raise ValueError(path)
