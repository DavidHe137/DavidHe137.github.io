"""Household dyn props for the washer/dryer/sweeper/door-pull jobs (animation request, SPEC §16/§20b):
dyn_sponge, dyn_pastry_brush, dyn_tea_towel_wad, dyn_fridge_cord. Grip convention per docs/contracts/props.md."""
import math
import random
import numpy as np
import bpy
from mathutils import Vector, Matrix
import props_lib as L
import props_tex as T
from props_lib import W
from props_dress import simple
from props_hero import wood_mat

TOOL_AXIS = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))  # Blender +X -> glTF +Z


def grip(root, i, p):
    e = L.empty(f"socket_grip_{i}", W(*p), root, size=0.006)
    e["order"] = i
    return e


def build_sponge():
    """Kitchen sponge 9 x 6 x 3 cm, yellow foam + green scrub layer on top (glTF +Y). Origin at its centre."""
    root = L.empty("dyn_sponge", (0, 0, 0))
    foam = L.box("sponge_foam", 0.09, 0.06, 0.022, bevel=0.005, segs=3, loc=(0, 0, -0.004), parent=root)
    for v in foam.data.vertices:  # slightly squashed, soft
        v.co.z *= 1 - 0.15 * (abs(v.co.x) / 0.045) ** 2
    u, v = T.grid(256, 256)
    pores = T.worley(u, v, 70, 70, seed=5001)[0]
    pore = T.smoothstep(0.32, 0.0, pores)
    wet = T.smoothstep(0.3, 0.8, T.fbm(u, v, 5, 5, 4, seed=5002))
    col = T.lerp(T.srgb("#efc338"), T.srgb("#b88e1c"), pore * 0.8)
    col = T.lerp(col, col * 0.8, wet * 0.4)
    L.set_mat(foam, L.pbr("FABRIC_sponge_foam", base=col, rough=np.clip(0.95 - 0.35 * wet, 0, 1), normal=T.height_to_normal(-pore * 0.0007, 0.1 / 256, 0.1 / 256)))
    scrub = L.box("sponge_scrub", 0.09, 0.06, 0.008, bevel=0.0018, segs=2, loc=(0, 0, 0.011), parent=root)
    f = T.fbm(u, v, 120, 120, 3, seed=5003)
    L.set_mat(scrub, L.pbr("FABRIC_scrub_pad", base=T.lerp(T.srgb("#2c6a34"), T.srgb("#1a4a22"), np.clip(0.5 + f, 0, 1)), rough=0.95, normal=T.height_to_normal(f * 0.0004, 0.1 / 256, 0.1 / 256)))
    root["grip"] = "centre at origin; scrub side +Y; long side along X"
    grip(root, 0, (-0.04, 0, 0))
    grip(root, 1, (0.04, 0, 0))
    L.collider(root, "box", (0.09, 0.03, 0.06), mass=0.012)
    return root


def build_pastry_brush():
    """Pastry brush: origin at the handle end, +Z to the bristle tip at 0.175 m."""
    root = L.empty("dyn_pastry_brush", (0, 0, 0))
    parts = []
    # handle along Blender +X from 0 to 0.11
    hd, _ = L.sweep("brush_handle", L.resample([(0.0, 0, 0), (0.11, 0, 0)], 0.005), lambda t: (0.0065 + 0.0015 * math.sin(math.pi * t) - 0.0012 * t, 0.0042 + 0.0008 * math.sin(math.pi * t)), seg=16)
    L.set_mat(hd, wood_mat("WOOD_pastry_brush", 128, 512, 0.04, 0.12, ("#c89a64", "#a07444"), 5011, ring=0.001, rough=(0.4, 0.55), along="u", coat=0.2))
    hole, _ = L.lathe("brush_hole", [(0.0, -0.0046), (0.002, -0.0046), (0.002, 0.0046), (0.0, 0.0046)], seg=16)
    hole.rotation_euler = (math.pi / 2, 0, 0)
    hole.location = (0.012, 0, 0)
    L.bake_transform(hole)
    L.set_mat(hole, simple("MAT_hole_dark", "#1a1410", 0.9))
    fer = L.box("brush_ferrule", 0.022, 0.034, 0.008, bevel=0.0015, segs=2, loc=(0.121, 0, 0))
    L.bake_transform(fer)
    L.set_mat(fer, simple("MET_brush_ferrule", "#c8c8c4", 0.3, 1.0))
    # bristles: a fan of thin strands to 0.175, slightly splayed, tips oil/egg stained
    strands = []
    rnd = random.Random(5012)
    for k in range(70):
        y = rnd.uniform(-0.016, 0.016)
        zz = rnd.uniform(-0.0035, 0.0035)
        tip = 0.175 + rnd.uniform(-0.003, 0.002)
        path = [(0.131, y, zz), (tip, y * 1.08 + rnd.uniform(-0.001, 0.001), zz * 1.3)]
        s, _ = L.sweep("bristle", path, lambda t: 0.00055 * (1 - 0.5 * t), seg=4)
        strands.append(s)
    br = L.join(strands, "brush_bristles")
    u, v = T.grid(16, 64)
    L.set_mat(br, L.pbr("FABRIC_brush_bristles", base=T.lerp(T.srgb("#efe2c4"), T.srgb("#d8a040"), T.smoothstep(0.03, 0.05, v * 0.06)), rough=0.6))
    for o in (hd, hole, fer, br):
        o.parent = root
        o.matrix_basis = TOOL_AXIS
        L.bake_transform(o)
    root["grip"] = "origin at the handle end; +Z to the bristle tip (z 0.175); flat face of the brush faces ±X... bristles fan along glTF X"
    for i, z in enumerate((0.015, 0.045, 0.075, 0.1)):
        grip(root, i, (0, 0, z))
    L.empty("socket_bristle_tip", W(0, 0, 0.175), root)
    L.collider(root, "capsule", (0.012, 0.175), offset=(0, 0, 0.0875), mass=0.025)
    return root


def build_tea_towel_wad():
    """A bunched tea towel the dryer holds, one corner trailing. Origin at the bunch centre."""
    root = L.empty("dyn_tea_towel_wad", (0, 0, 0))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0)
    b = bpy.context.active_object
    rnd = random.Random(5021)
    ph = [rnd.random() * 10 for _ in range(6)]
    for v in b.data.vertices:
        c = v.co.copy()
        d = 1 + 0.16 * math.sin(c.x * 5 + ph[0]) * math.sin(c.y * 4 + ph[1]) + 0.1 * math.sin(c.z * 9 + c.x * 6 + ph[2]) \
            - 0.12 * max(0.0, math.sin(c.x * 11 + c.y * 7 + ph[3])) ** 4
        v.co = (c.x * d * 0.045, c.y * d * 0.035, c.z * d * 0.03)
    b.name = "towel_bunch"
    # trailing corner: a draped flap from the bunch side
    nu, nv = 10, 16
    verts, faces, uvs = [], [], []
    for i in range(nu + 1):
        for j in range(nv + 1):
            s, t = i / nu, j / nv
            w = 0.07 * (1 - 0.85 * t)
            x = 0.035 + 0.02 * t
            y = (s - 0.5) * w
            z = -0.09 * t ** 1.3 + 0.006 * math.sin(s * 9 + t * 5)
            verts.append((x + 0.01 * math.sin(t * 3), y, z))
            uvs.append((s * 0.07 / 0.2, t * 0.1 / 0.2))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            faces.append((a, a + nv + 1, a + nv + 2, a + 1))
    flap = L.mesh_obj("towel_corner", verts, faces, uvs)
    L.solidify(flap, 0.0022, 0)
    # spherical UVs on the bunch are fine for a tiling waffle weave
    S = 512
    u, v = T.grid(S, S)
    X, Y = u * 0.2, v * 0.2
    waffle = (np.abs(np.sin(X / 0.0024 * np.pi)) * np.abs(np.sin(Y / 0.0024 * np.pi))) ** 0.5
    stripe = ((Y % 0.1) > 0.02) & ((Y % 0.1) < 0.032)
    col = np.where(stripe[..., None], T.srgb("#2a4a7a"), T.lerp(T.srgb("#efe8da"), T.srgb("#ddd2bc"), T.fbm(u, v, 8, 8, 4, seed=5022) * 0.5 + 0.5))
    damp = T.smoothstep(0.4, 0.8, T.fbm(u, v, 4, 4, 4, seed=5023))
    col = T.lerp(col, col * 0.82, damp * 0.5)
    m = L.pbr("FABRIC_tea_towel", base=col, rough=0.9, sheen=0.6, sheen_rough=0.6, double_sided=True, normal=T.height_to_normal(waffle * 0.0003, 0.2 / S, 0.2 / S))
    for o in (b, flap):
        L.set_mat(o, m)
    tw = L.join([b, flap], "tea_towel_wad")
    tw.parent = root
    root["grip"] = "origin at the bunch centre; corner trails toward +X and down"
    grip(root, 0, (-0.03, 0.0, 0.0))
    grip(root, 1, (0.03, 0.0, 0.0))
    L.empty("socket_corner", W(0.055, -0.09, 0.0), root)
    L.collider(root, "sphere", (0.04,), mass=0.05)
    return root


def build_fridge_cord():
    """Kitchen-twine pull cord tied to a fridge door handle. Origin = the knot on the handle; hangs along -Y.
    The director/engine parents it to the environment's fridge door at socket_fridge_handle_low_l."""
    root = L.empty("dyn_fridge_cord", (0, 0, 0))
    twine = L.pbr("FABRIC_twine_cord", base=T.srgb("#c8a878"), rough=0.9, sheen=0.6)
    loop = [(0.014 * math.cos(a), 0.014 * math.sin(a), 0.003 * math.sin(2 * a)) for a in np.linspace(0, 2 * math.pi, 28)]
    lp, _ = L.sweep("cord_knot_loop", loop, 0.0014, seg=6, cap=False)
    hang = [(0.0, -0.014, 0.0)] + [(0.004 * math.sin(t * 7), -0.014 - 0.01 * t, -0.28 * t) for t in np.linspace(0.02, 1, 30)]
    hg, _ = L.sweep("cord_hang", hang, 0.0014, seg=6)
    # wooden toggle bead at the bottom for paws to grab
    bead, _ = L.lathe("cord_bead", L.fillet([(0.0, -0.012), (0.007, -0.01), (0.008, 0.0), (0.007, 0.01), (0.0, 0.012)], [0, 0.004, 0.005, 0.004, 0], 4), seg=20)
    bead.location = hang[-1]
    L.bake_transform(bead)
    cord = L.join([lp, hg], "fridge_cord")
    for o in (cord,):
        L.set_mat(o, twine)
    L.set_mat(bead, wood_mat("WOOD_cord_bead", 64, 64, 0.03, 0.03, ("#a8784a", "#7a5030"), 5031, ring=0.0015, rough=(0.4, 0.55), along="u"))
    for o in (cord, bead):
        o.parent = root
    root["grip"] = "origin at the knot on the handle; cord hangs -Y (glTF) 0.28 m to a bead"
    grip(root, 0, (0.0, -0.20, -0.01))
    grip(root, 1, (0.0, -0.28, -0.01))
    L.collider(root, "capsule", (0.008, 0.28), offset=(0, -0.14, 0), mass=0.01)
    return root


BUILDERS = {
    "sponge": build_sponge,
    "pastry_brush": build_pastry_brush,
    "tea_towel_wad": build_tea_towel_wad,
    "fridge_cord": build_fridge_cord,
}
