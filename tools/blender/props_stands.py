"""Extra rat stands requested by animation (tin cans by the pot, porter steps by the sink).
Each stand_* root has socket_stand_top; positions/params come from content/scene/props.json."""
import math
import random
import numpy as np
import props_lib as L
import props_tex as T
import props_layout as PL
from props_dress import simple


def tin_can(name, radius, height, label_seed=0, label_col="#b8402a"):
    """Upturned tin can (open end down): ribbed steel body, rolled rims, paper label, closed top = standing surface."""
    root = L.empty(name, (0, 0, 0))
    PL.place(root, name)
    r, h = radius, height
    prof = [(r - 0.0015, 0.0), (r, 0.0008), (r + 0.0008, 0.003), (r, 0.006)]
    for k in range(1, 12):  # beads
        z = 0.006 + (h - 0.012) * k / 12
        prof += [(r, z - 0.003), (r - 0.0008, z), (r, z + 0.003)]
    prof += [(r, h - 0.006), (r + 0.0008, h - 0.003), (r, h - 0.0008), (r - 0.0015, h), (r - 0.004, h - 0.0015), (0.0, h - 0.0015)]
    body, _ = L.lathe(name + "_body", prof, seg=56, parent=root)
    u, v = T.grid(L.res(512), L.res(256))
    n = T.fbm(u, v, 30, 10, 4, seed=4000 + label_seed) * T.smoothstep(0.97, 0.9, v)  # no radial pinch on the closed end
    label = (v > 0.18) & (v < 0.8)
    col = np.where(label[..., None], T.lerp(T.srgb(label_col), T.srgb("#e8dcc0"), (np.abs(v - 0.49) < 0.08) * 0.9), T.ramp(np.clip(0.5 + 0.4 * n, 0, 1), [(0, "#8a8c8e"), (1, "#c4c6c8")]))
    scuff = T.smoothstep(0.6, 0.9, T.fbm(u, v, 12, 8, 4, seed=4010 + label_seed)) * label
    col = T.lerp(col, T.srgb("#d8cfb8"), scuff * 0.5)
    rough = np.where(label, 0.6, 0.28 + 0.1 * n)
    metal = np.where(label, 0.0, 1.0)
    L.set_mat(body, L.pbr(f"MET_tin_can_{label_seed}", base=col, rough=rough, metal=metal))
    L.empty("socket_stand_top", (0, 0, h), root)
    L.collider(root, "capsule", (r, h), offset=(0, h / 2, 0), mass=0.06)
    return root


def build_stand_blancher():
    p = PL.params("stand_blancher")
    return tin_can("stand_blancher", p.get("radius", 0.042), p.get("top_y", 1.062) - PL.PROPS["stand_blancher"]["pos"][1], 1, "#2a6a3a")


def build_stand_noodle_cook():
    p = PL.params("stand_noodle_cook")
    return tin_can("stand_noodle_cook", p.get("radius", 0.038), p.get("top_y", 1.04) - PL.PROPS["stand_noodle_cook"]["pos"][1], 2, "#b8402a")


def build_stand_porters():
    """Two 4 cm steps beside the sink drain spot: a kitchen sponge (a) and a small wooden block (b)."""
    out = []
    for name, kind in (("stand_porter_a", "sponge"), ("stand_porter_b", "block")):
        root = L.empty(name, (0, 0, 0))
        PL.place(root, name)
        if kind == "sponge":
            foam = L.box("sponge_foam", 0.09, 0.06, 0.03, bevel=0.006, segs=3, loc=(0, 0, 0.015), parent=root)
            u, v = T.grid(256, 256)
            pores = T.worley(u, v, 60, 60, seed=4021)[0]
            L.set_mat(foam, L.pbr("FABRIC_sponge", base=T.lerp(T.srgb("#e8c040"), T.srgb("#b89020"), T.smoothstep(0.3, 0.0, pores)), rough=0.95,
                                  normal=T.height_to_normal(-T.smoothstep(0.3, 0.0, pores) * 0.0006, 0.1 / 256, 0.1 / 256)))
            scrub = L.box("sponge_scrub", 0.09, 0.06, 0.01, bevel=0.002, segs=2, loc=(0, 0, 0.035), parent=root)
            L.set_mat(scrub, simple("FABRIC_scrub_pad", "#2a6a3a", 0.95))
            h = 0.04
        else:
            blk = L.box("step_block", 0.09, 0.06, 0.04, bevel=0.003, segs=2, loc=(0, 0, 0.02), parent=root)
            from props_hero import wood_mat
            L.set_mat(blk, wood_mat("WOOD_step_block", 256, 256, 0.12, 0.12, ("#b88a58", "#8a6038"), 4031, ring=0.002, rough=(0.5, 0.65), along="u"))
            h = 0.04
        L.empty("socket_stand_top", (0, 0, h), root)
        L.collider(root, "box", (0.09, h, 0.06), offset=(0, h / 2, 0), mass=0.03)
        out.append(root)
    top = L.empty("stand_porters_group", (0, 0, 0))
    for r in out:
        r.parent = top
    return top


BUILDERS = {
    "stand_blancher": build_stand_blancher,
    "stand_noodle_cook": build_stand_noodle_cook,
    "stand_porters": build_stand_porters,
}
