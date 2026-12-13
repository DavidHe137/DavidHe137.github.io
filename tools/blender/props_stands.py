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


def tea_tin(name, sx, sy, h, seed=1, label_col="#2a6a3a", band="#e8dcc0"):
    """Rectangular tea tin standing on end: a two-rat platform (SPEC §20b). Local +y faces the work (yaw in manifest)."""
    root = L.empty(name, (0, 0, 0))
    PL.place(root, name)
    body = L.box(name + "_body", sx, sy, h - 0.003, bevel=0.004, segs=3, loc=(0, 0, (h - 0.003) / 2), parent=root, uv_scale=0.25)
    lid = L.box(name + "_lid", sx + 0.003, sy + 0.003, 0.012, bevel=0.003, segs=2, loc=(0, 0, h - 0.006), parent=root, uv_scale=0.25)
    u, v = T.grid(L.res(256), L.res(256))
    n = T.fbm(u, v, 14, 14, 3, seed=4100 + seed)
    stripes = (np.abs(((v * 6) % 1.0) - 0.5) < 0.08)
    col = np.where(stripes[..., None], T.srgb(band), T.lerp(T.srgb(label_col), T.srgb("#1a1a1a"), 0.15 * n))
    scuff = T.smoothstep(0.55, 0.85, T.fbm(u, v, 10, 10, 4, seed=4110 + seed))
    col = T.lerp(col, T.srgb("#b8b8b0"), scuff * 0.35)
    L.set_mat(body, L.pbr(f"PAINT_tea_tin_{seed}", base=col, rough=np.clip(0.35 + 0.2 * scuff, 0, 1), metal=0.3 + 0.5 * scuff))
    L.set_mat(lid, simple("MET_tea_tin_lid", "#b8b4a8", 0.3, 1.0))
    L.empty("socket_stand_top", (0, 0, h + 0.0003), root)
    L.collider(root, "box", (sx + 0.003, h, sy + 0.003), offset=(0, h / 2, 0), mass=0.15)
    root["note"] = f"two-rat platform {sx*100:.0f} x {sy*100:.0f} cm, top {h*100:.1f} cm above its base"
    return root


def build_stand_blancher():
    """Two-rat dip platform beside the pot (animation r3: 0.10 x 0.07, top y 1.06, long side facing the pot)."""
    p = PL.params("stand_blancher")
    return tea_tin("stand_blancher", p.get("sx", 0.10), p.get("sy", 0.07), p.get("top_y", 1.06) - PL.PROPS["stand_blancher"]["pos"][1], 1, "#2a6a3a")


def build_stand_ladle():
    """Riser in front of the wok for the two-rat ladle crew (animation: ~4.6 cm, 0.10 x 0.07)."""
    p = PL.params("stand_ladle")
    return tea_tin("stand_ladle", p.get("sx", 0.10), p.get("sy", 0.07), p.get("top_y", 1.001) - PL.PROPS["stand_ladle"]["pos"][1], 2, "#a83a2a")


def build_stand_noodle_cook():
    p = PL.params("stand_noodle_cook")
    return tin_can("stand_noodle_cook", p.get("radius", 0.038), p.get("top_y", 1.04) - PL.PROPS["stand_noodle_cook"]["pos"][1], 2, "#b8402a")


def build_stand_porters():
    """Two 7 cm steps beside the sink drain spot: a kitchen sponge (a) and a small wooden block (b)."""
    out = []
    for name, kind in (("stand_porter_a", "sponge"), ("stand_porter_b", "block")):
        root = L.empty(name, (0, 0, 0))
        PL.place(root, name)
        from props_hero import wood_mat
        wm = wood_mat("WOOD_step_block", 256, 256, 0.12, 0.12, ("#b88a58", "#8a6038"), 4031, ring=0.002, rough=(0.5, 0.65), along="u")
        if kind == "sponge":  # 7 cm: wooden block with a kitchen sponge on top
            blk = L.box("step_block_a", 0.09, 0.06, 0.04, bevel=0.003, segs=2, loc=(0, 0, 0.02), parent=root)
            L.set_mat(blk, wm)
            foam = L.box("sponge_foam", 0.088, 0.058, 0.02, bevel=0.005, segs=3, loc=(0, 0, 0.05), parent=root)
            u, v = T.grid(256, 256)
            pores = T.worley(u, v, 60, 60, seed=4021)[0]
            L.set_mat(foam, L.pbr("FABRIC_sponge", base=T.lerp(T.srgb("#e8c040"), T.srgb("#b89020"), T.smoothstep(0.3, 0.0, pores)), rough=0.95,
                                  normal=T.height_to_normal(-T.smoothstep(0.3, 0.0, pores) * 0.0006, 0.1 / 256, 0.1 / 256)))
            scrub = L.box("sponge_scrub", 0.088, 0.058, 0.01, bevel=0.002, segs=2, loc=(0, 0, 0.065), parent=root)
            L.set_mat(scrub, simple("FABRIC_scrub_pad", "#2a6a3a", 0.95))
        else:  # 7 cm: two stacked wooden blocks, the top one turned
            blk = L.box("step_block_b0", 0.09, 0.06, 0.04, bevel=0.003, segs=2, loc=(0, 0, 0.02), parent=root)
            L.set_mat(blk, wm)
            blk2 = L.box("step_block_b1", 0.085, 0.058, 0.03, bevel=0.003, segs=2, loc=(0.002, 0.001, 0.055), parent=root)
            blk2.rotation_euler = (0, 0, math.radians(4))
            L.set_mat(blk2, wm)
        h = 0.07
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
    "stand_ladle": build_stand_ladle,
}
