"""Vintage portable suitcase turntable for the dance break (SPEC §19; docs/agent-notes/dance.md).

    blender -b -P tools/blender/music_record_player.py -- --out assets/build/record_player.glb [--fast]
    node tools/optimize.mjs assets/build/record_player.glb assets/models/record_player.glb

A 1960s-style 4-speed portable playing a 7" single at 45 rpm: oxblood + cream tolex case with
cream piping and saddle stitching, brass corner caps / latches / hinges, a leather carry handle,
the lid hinged up behind with a gold-flecked speaker-cloth grille, a cream enamel deck plate,
a chrome tonearm (headshell, cartridge, knurled counterweight) on a bakelite turret, an arm rest
with clip, a cue lever, speed + volume knobs, a pilot lamp, a heavy platter with rubber mat and
the big-hole 45 hub, and a record with a groove normal map and an original paper label.

Sizes: docs/facts/dance_record.json. Exported already in world placement (root node
`record_player` at the sill point). Animatable nodes: rp_platter (local Y spin), rp_tonearm
(yaw about Y at the pivot) > rp_tonearm_lift (pitch about X; negative = stylus up),
rp_cue_lever (pitch about X; negative = up), rp_lid (open pose baked into its rotation).
Root extras `rp_meta` (JSON string) carries the yaw angles and other constants.

Coordinates below are Blender prop-local: x right, y BACK (glTF -Z), z up; front = -y.
"""
import json
import math
import os
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music_lib_geo as G  # noqa: E402
import music_lib_tex as T  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[argv.index("--out") + 1] if "--out" in argv else "assets/build/record_player.glb"
FAST = "--fast" in argv
if FAST:
    T.TEX_SCALE = 0.25
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

# ================================================================== PARAMS (SPEC §21: data over code)
# Every tunable lives here. Override any of them without touching code:
#   blender -b -P music_record_player.py -- --out ... --params my.json   ({"WORLD": [-0.6, 1.0, -0.7], "RPM": 33.333})
# Placement and sizes are recorded with sources in docs/facts/dance_record.json.
WORLD = (-0.58, 1.00, -0.728)      # glTF world position of the root (sill top, case centre)
CW, CD, RC = 0.320, 0.190, 0.016   # case width, depth, plan corner radius
ZB = 0.005                          # case bottom (feet below)
ZT = 0.088                          # case rim top
ZD = 0.083                          # deck plate top
LIP = 0.010                         # rim lip width (deck plate inset)
LH = 0.031                          # lid shell height
LID_OPEN = math.radians(-90.5)      # rp_lid rotation about X (negative opens up/back)
PLATE_W, PLATE_D = CW - 2 * LIP, CD - 2 * LIP

C = Vector((-0.050, 0.000))         # platter centre
REC_R, HOLE_R, LABEL_R = 0.0873, 0.0191, 0.045   # 7" record: 174.6 mm, 38.2 mm hole, ~3.5" label
GROOVE_OUT, GROOVE_IN = 0.0841, 0.0540           # first groove (168.3 mm dia) / end of programme (108 mm)
Z_MAT = 0.017                       # record bottom above ZD
Z_GROOVE = 0.00135                  # groove-area top above record bottom
Z_LABEL = 0.0018
P = Vector((0.115, 0.058))          # tonearm pivot
ARM_L = 0.135                       # pivot -> stylus
REST_YAW = -0.25                    # arm rest angle: ~29 deg swing to the lead-in like a real portable
LIFT = -0.085                       # rp_tonearm_lift rotation.x when lifted (~11 mm at the stylus)
CUE_UP = -0.42
RPM = 45.0
SPEED_KNOB = Vector((-0.124, -0.068))
VOLUME_KNOB = Vector((0.046, -0.068))
KNOB_R = 0.0105
LAMP = Vector((0.020, -0.074))
CUE = Vector((0.137, 0.030))
MARK = Vector((0.052, -0.026))
STAGE_WORLD = (-0.80, 1.00, -0.70)
STAGE_YAW = -60.0                   # deg; rat at the stage faces +Z turned toward the player
SILL_FRONT_LOCAL_Y = -0.098         # prop-local y of the sill's front edge (contact-shadow decal stops there)
PALETTE = {"tolex_a": ["#3e0c0c", "#5c1515", "#74201c"], "tolex_b": ["#b9ab8e", "#d2c5a6", "#e2d7bc"]}
TEX = {"tolex_px_per_m": 2048, "deck": 1024, "vinyl": 1024, "tile": 512, "label": 1024}
SEG = {"record": 96, "platter": 64, "knob": 48, "rrect_step": 0.012, "rrect_corner": 8, "fillet": 5}

# ---- style: a data swap. "mcm" (default, user direction 2026-12-13) = mid-century walnut plinth with an
# aluminium front band, backlit lattice grille and a smoked-acrylic dust cover; "suitcase" = the r8 portable.
STYLE = "mcm"
STYLES = {
    "suitcase": {},
    "mcm": {
        "WORLD": (-0.58, 1.00, -0.723),   # front edge 3 mm inside the sill nosing (z -0.63), cover clears the glass
        "CW": 0.340, "CD": 0.180, "RC": 0.003,
        "ZB": 0.016,                      # tapered legs (visible: the plinth floats)
        "ZT": 0.070, "ZD": 0.070,         # plinth top = deck top (54 mm body: low and wide)
        "LH": 0.045,                      # dust-cover height (clears the counterweight by ~4 mm when closed)
        "LID_OPEN": math.radians(-88.0),
        "C": Vector((-0.062, 0.000)), "HOLE_R": 0.00362, "LABEL_R": 0.045,
        "Z_MAT": 0.016,
        "P": Vector((0.112, 0.046)),
        "REST_YAW": -0.25,
        "SILL_FRONT_LOCAL_Y": -0.093,
    },
}
MCM = {   # mid-century specifics (sizes in metres, colours sRGB hex)
    "frame_depth": 0.012,                 # aluminium front band depth
    "frame_margin": 0.0055,               # band lip around the grille window
    "band": (0.012, 0.024),               # band bottom (above the plinth underside) and height: ~44 % of the front
    "grille_cell": 0.0035,                # diamond lattice pitch
    "glow": "#e8822e",                    # warm amber backlight
    "glow_on": 1.3, "glow_idle": 0.07,    # emissive strength playing / standby (runtime reads these)
    "walnut": ["#22140b", "#331f11", "#452b18", "#583822"],   # dark chocolate walnut (reads right under 2700 K pendants)
    "label": "#2e5a5c",                   # plain label (no text, no marks)
    "cover_t": 0.003, "cover_alpha": 0.14, "cover_tint": "#7a6e62",
    "foot_r": 0.0080, "foot_inset": (0.034, 0.030),   # tapered aluminium legs
    "knobs": [(0.118, -0.064), (0.146, -0.064)], "knob_r": 0.0075,
    "cue": (0.150, 0.022),
    "hinge_x": 0.115,
}
# ================================================================== end PARAMS

if "--style" in argv:
    STYLE = argv[argv.index("--style") + 1]
globals().update(STYLES[STYLE])
if "--params" in argv:
    with open(argv[argv.index("--params") + 1]) as fh:
        for k, v in json.load(fh).items():
            if k in ("C", "P", "SPEED_KNOB", "VOLUME_KNOB", "LAMP", "CUE", "MARK"):
                v = Vector(v)
            globals()[k] = v
# derived (after style + params)
PLATE_W, PLATE_D = CW - 2 * LIP, CD - 2 * LIP
Z_TURRET = ZD + 0.016
Z_TIP = ZD + Z_MAT + Z_GROOVE       # stylus tip height when playing
Z_ARM = Z_TIP + 0.0127              # arm tube axis (cartridge + headshell stack above the stylus tip)


def needle_at(yaw):
    return P + ARM_L * Vector((math.sin(yaw), -math.cos(yaw)))


def yaw_for_radius(r):
    lo, hi = -1.4, 0.3
    f = lambda y: (needle_at(y) - C).length - r  # noqa: E731
    # distance decreases as yaw goes negative from rest; bisect where it crosses r
    a, b = lo, REST_YAW
    for _ in range(80):
        m = (a + b) / 2
        if f(m) > 0:
            b = m
        else:
            a = m
    return (a + b) / 2


YAW_LEAD = yaw_for_radius(GROOVE_OUT - 0.0004)
YAW_RUNOUT = yaw_for_radius(GROOVE_IN - 0.0015)
YAW_MID = yaw_for_radius((GROOVE_OUT + GROOVE_IN) / 2)


# ================================================================== textures

GRAIN_M = 0.03  # metres covered by one tile of the tolex grain normal


def grain_normal(n=512, seed=5):
    """Tileable leatherette pebble grain (~0.8 mm cells + crinkle), as an encoded normal map."""
    N = T.res(n)
    u, v = T.grid(N, N)
    f1, f2, _ = T.worley(u, v, GRAIN_M / 0.0008, GRAIN_M / 0.0008, seed=seed)
    peb = np.sqrt(np.clip(1.0 - f1 * 1.1, 0, 1))
    crease = T.smoothstep(0.07, 0.0, f2 - f1)
    fine = T.fbm(u, v, 40, 40, 3, seed + 1)
    h = peb * 0.00006 - crease * 0.00003 + fine * 0.000006
    return T.height_to_normal(h.astype(np.float32), GRAIN_M / N, GRAIN_M / N)


def tolex_strip(name, Ut, Vt, stops, wear_stops, v_edges, u_corners, stitch_v, thread, seed, px_per_m=None):
    px_per_m = px_per_m or TEX["tolex_px_per_m"]
    """Unique (non-tiling) leatherette texture for a lofted wall strip.
    Ut/Vt: strip size in metres; v_edges: v (m) of rolled edges (wear); u_corners: u (m) of corners."""
    Wd = T.res(int(Ut * px_per_m))
    Hd = T.res(max(64, int(Vt * px_per_m)))
    u, v = T.grid(Wd, Hd)
    um, vm = u * Ut, v * Vt
    # pebble grain (~0.9 mm cells) + fine crinkle
    f1, f2, cid = T.worley(u, v, Ut / 0.0013, Vt / 0.0013, seed=seed)
    peb = np.sqrt(np.clip(1.0 - f1 * 1.15, 0, 1))
    crease = T.smoothstep(0.08, 0.0, f2 - f1)
    mott = T.fbm(u, v, Ut / 0.03, max(1, Vt / 0.03), 5, seed + 1)
    big = T.fbm(u, v, Ut / 0.12, max(1, Vt / 0.12), 3, seed + 2) * 0.4
    # wear: rolled edges and corners, broken up by noise
    de = np.full(u.shape, 1.0, np.float32)
    for ve in v_edges:
        de = np.minimum(de, np.abs(vm - ve))
    dc = np.full(u.shape, 1.0, np.float32)
    for uc in u_corners:
        dc = np.minimum(dc, np.abs(um - uc))
    edge = np.exp(-de / 0.0040) * (0.35 + 0.65 * (vm < min(v_edges) + 0.01))  # bottom edge takes the knocks
    corner = np.exp(-dc / 0.014) * np.exp(-de / 0.025)
    brk = T.fbm(u, v, Ut / 0.012, max(1, Vt / 0.012), 4, seed + 3)
    wear = np.clip((edge * 0.9 + corner * 1.25) + brk * 0.6 - 0.38, 0, 1)
    wear = T.smoothstep(0.1, 0.75, wear)
    deep = T.smoothstep(0.75, 1.0, wear + 0.25 * brk)          # backing shows through
    # stitching (saddle stitch ~4 mm pitch) just below each stitch line
    st = np.zeros(u.shape, np.float32)
    groove = np.zeros(u.shape, np.float32)
    for sv in stitch_v:
        dv = np.abs(vm - sv)
        jit = 0.00035 * T.vnoise(u, v * 0 + 0.5, int(Ut / 0.004), 1, seed + 11)
        ph = ((um + jit) % 0.0040) / 0.0040
        dash = T.smoothstep(0.0, 0.08, ph) * T.smoothstep(0.72, 0.62, ph)
        across = np.clip(1 - (dv / 0.00055) ** 2, 0, 1)
        st = np.maximum(st, dash * np.sqrt(across))
        groove = np.maximum(groove, np.exp(-(dv / 0.0009) ** 2))
    # scuffs (light, rough), rubbed patches and grime toward the base / in the stitch groove
    scuff = T.scratches(u, v, int(60 * Ut), seed + 5, length=(0.004, 0.025), width_px=1.6)
    scuff = np.maximum(scuff, T.scratches(u, v, int(25 * Ut), seed + 6, length=(0.01, 0.05), width_px=2.5) * 0.6)
    rub = T.smoothstep(0.6, 0.9, T.fbm(u, v, Ut / 0.05, max(1, Vt / 0.05), 4, seed + 7)) * 0.25
    # hand wear: around the front handle and the two latches (front face = u near 0 / Ut)
    du0 = np.minimum(um, Ut - um)
    vmid = (min(v_edges) + max(v_edges)) / 2
    hand = np.exp(-(du0 / 0.05) ** 2) * np.exp(-((vm - vmid) / 0.03) ** 2)
    for ul in (0.098, Ut - 0.098):
        hand = np.maximum(hand, np.exp(-((um - ul) / 0.022) ** 2) * np.exp(-((vm - max(v_edges)) / 0.025) ** 2))
    hand = hand * (0.6 + 0.4 * T.fbm(u, v, Ut / 0.01, max(1, Vt / 0.01), 3, seed + 9))
    grime = np.exp(-np.abs(vm - min(v_edges)) / 0.012) * (0.6 + 0.4 * T.fbm(u, v, Ut / 0.02, max(1, Vt / 0.02), 3, seed + 8))
    # colour
    base = T.ramp(np.clip(0.5 + 0.45 * mott + 0.25 * big, 0, 1), stops)
    wcol = T.ramp(np.clip(0.5 + 0.5 * brk, 0, 1), wear_stops)
    base = T.lerp(base, wcol, wear * 0.75)
    base = T.lerp(base, T.srgb("#8c7c68"), deep * 0.75)   # fabric backing shows at the corners
    base = T.lerp(base, base * 0.78, groove * 0.5)
    base = T.lerp(base, wcol, np.clip(scuff * 0.8 + rub * 0.35, 0, 1))
    base = T.lerp(base, base * 0.72, hand * 0.55)  # hand oils darken
    base = T.lerp(base, base * 0.62, np.clip(grime * 0.45 + groove * 0.25, 0, 1))
    base = T.lerp(base, T.ramp(0.5 + 0.3 * brk, thread), st)
    # grime toward the bottom of the walls
    rough = 0.68 + 0.06 * mott - 0.20 * wear + 0.05 * deep - 0.18 * hand
    rough = rough + 0.15 * scuff - 0.12 * rub + 0.08 * grime
    rough = np.where(st > 0.3, 0.7, rough)
    ao = np.clip(1 - 0.45 * groove - 0.35 * grime - 0.25 * T.smoothstep(0.3, 0.0, np.abs(st - 0.5)) * (st > 0.05), 0.3, 1).astype(np.float32)
    h = mott * 0.00002
    h = h - groove * 0.00012 + st * 0.00018 - scuff * 0.00002
    del h
    return T.pbr(name, base=base, rough=np.clip(rough, 0.3, 0.95).astype(np.float32), ao=ao, normal=GRAIN,
                 normal_tile=(Ut / GRAIN_M, Vt / GRAIN_M), normal_strength=1.4)


def tolex_tile(name, stops, seed, size_m=0.08, n=512, wear=0.0):
    N = T.res(n)
    u, v = T.grid(N, N)
    f1, f2, _ = T.worley(u, v, size_m / 0.0013, size_m / 0.0013, seed=seed)
    peb = np.sqrt(np.clip(1.0 - f1 * 1.15, 0, 1))
    crease = T.smoothstep(0.08, 0.0, f2 - f1)
    mott = T.fbm(u, v, 3, 3, 5, seed + 1)
    base = T.ramp(np.clip(0.5 + 0.45 * mott, 0, 1), stops) * (0.86 + 0.14 * peb[..., None]) * (1 - 0.18 * crease[..., None])
    rough = np.clip(0.72 + 0.08 * mott + 0.1 * crease, 0.3, 0.95).astype(np.float32)
    h = (peb * 0.00005 + mott * 0.00002 - crease * 0.00002).astype(np.float32)
    return T.pbr(name, base=base, rough=rough, normal=T.height_to_normal(h, size_m / N, size_m / N))


def metal_tile(name, col, rough0, rough_var, seed, n=512, tarnish=None, brushed=False):
    N = T.res(n)
    u, v = T.grid(N, N)
    f = T.fbm(u, v, 4, 4, 5, seed)
    smudge = T.smoothstep(0.1, 0.6, T.fbm(u, v, 3, 3, 4, seed + 1))
    sc = T.scratches(u, v, 60, seed + 2, length=(0.05, 0.4), width_px=1.2)
    rough = rough0 + rough_var * (0.5 * f + smudge) + 0.15 * sc
    base = np.broadcast_to(T.srgb(col), (N, N, 3)).copy()
    if tarnish is not None:
        tm = T.smoothstep(0.0, 0.7, T.fbm(u, v, 5, 5, 5, seed + 3) + 0.2)
        base = T.lerp(base, T.srgb(tarnish), tm * 0.55)
        rough = rough + 0.18 * tm
    if brushed:
        b = T.vnoise(u, v, 2, 600, seed + 4) * 0.5 + T.vnoise(u, v, 4, 1500, seed + 5) * 0.5
        rough = rough + 0.06 * b
        h = b * 0.000002
    else:
        h = f * 0.0000015
    nrm = T.height_to_normal(h.astype(np.float32), 0.02 / N, 0.02 / N)
    return T.pbr(name, base=base, rough=np.clip(rough, 0.04, 1).astype(np.float32), metal=1.0, normal=nrm)


def grille_cloth_v2(name, gw, gd, tile_m=0.014, n=256):
    """Speaker cloth: untiled base colour (sun fade toward the top of the open lid, a faint water
    stain, dust in the bulge) + a fine basket-weave normal tiled with KHR_texture_transform."""
    N = T.res(n)
    u, v = T.grid(N, N)
    threads = 12
    x, y = u * threads, v * threads
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    over = ((ix + iy) % 2) == 0
    warp = np.sin(np.pi * fx) ** 0.6
    weft = np.sin(np.pi * fy) ** 0.6
    h = np.maximum(warp * (0.6 + 0.4 * np.where(over, np.sin(np.pi * fy), 0.2)), weft * (0.6 + 0.4 * np.where(~over, np.sin(np.pi * fx), 0.2)))
    fiber = T.vnoise(u, v, threads * 6, threads * 6, 33)
    nrm = T.height_to_normal((h * 0.00009 + fiber * 0.000006).astype(np.float32), tile_m / N, tile_m / N)
    Wb, Hb = T.res(512), T.res(int(512 * gd / gw))
    ub, vb = T.grid(Wb, Hb)
    f = T.fbm(ub, vb, 6, 4, 5, 35)
    fade = T.smoothstep(0.75, 0.0, vb)            # lid-local -y (v small) is the top when open
    base = T.ramp(np.clip(0.5 + 0.35 * f, 0, 1), [(0, "#6a4a2c"), (1, "#86603a")])
    base = T.lerp(base, T.srgb("#a88a62"), fade * 0.35)
    sd = np.sqrt(((ub - 0.72) * gw / gd) ** 2 + (vb - 0.3) ** 2)
    stain = T.smoothstep(0.16, 0.05, sd + 0.05 * T.fbm(ub, vb, 6, 6, 4, 36))   # soft, irregular tide mark
    base = T.lerp(base, base * 0.86, stain * 0.5)
    streak = T.vnoise(ub, vb, 220, 2, 37) * 0.5 + T.vnoise(ub, vb, 2, 140, 38) * 0.5   # warp/weft dye variation
    base = base * (1 + 0.07 * streak[..., None])
    rough = np.clip(0.82 + 0.06 * f, 0.5, 0.95).astype(np.float32)
    return T.pbr(name, base=base, rough=rough, normal=nrm, normal_tile=(gw / tile_m, gd / tile_m), normal_strength=1.5,
                 sheen=0.35, sheen_tint=(1.0, 0.85, 0.62), sheen_rough=0.45)


def grille_cloth(name, tile_m=0.016, n=256):
    """Woven speaker cloth: chocolate basket weave with a gold lurex thread every 4th pick."""
    N = T.res(n)
    u, v = T.grid(N, N)
    threads = 12
    x = u * threads
    y = v * threads
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    over = ((ix + iy) % 2) == 0          # warp over weft
    warp = np.sin(np.pi * fx) ** 0.6     # round thread cross-section
    weft = np.sin(np.pi * fy) ** 0.6
    h_warp = warp * (0.6 + 0.4 * np.where(over, np.sin(np.pi * fy), 0.2))
    h_weft = weft * (0.6 + 0.4 * np.where(~over, np.sin(np.pi * fx), 0.2))
    top_is_warp = h_warp >= h_weft
    h = np.maximum(h_warp, h_weft)
    fib = T.vnoise(u, v, 8, 200, 31) * 0.5 + T.vnoise(u, v, 200, 8, 32) * 0.5
    fiber = np.where(top_is_warp, T.vnoise(u, v, threads * 6, threads, 33), T.vnoise(u, v, threads, threads * 6, 34))
    lurex = (iy % 4 == 1) & ~top_is_warp
    col_w = T.ramp(np.clip(0.5 + 0.4 * fiber, 0, 1), [(0, "#2a1a12"), (1, "#4a3020")])
    col_f = T.ramp(np.clip(0.5 + 0.4 * fiber, 0, 1), [(0, "#3a2618"), (1, "#5a3c26")])
    col = np.where(top_is_warp[..., None], col_w, col_f)
    col = np.where(lurex[..., None], T.ramp(np.clip(0.5 + 0.5 * fiber, 0, 1), [(0, "#8a6a2a"), (1, "#d8b060")]), col)
    col = col * (0.45 + 0.55 * h[..., None])
    rough = np.where(lurex, 0.35, 0.85 - 0.05 * fib).astype(np.float32)
    metal = np.where(lurex, 0.85, 0.0).astype(np.float32)
    nrm = T.height_to_normal((h * 0.00007 + fiber * 0.000006).astype(np.float32), tile_m / N, tile_m / N)
    return T.pbr(name, base=col, rough=rough, metal=metal, normal=nrm, sheen=0.3, sheen_tint=(1.0, 0.85, 0.6), sheen_rough=0.45)


def deck_material(art_dir):
    Wd = T.res(TEX["deck"])
    Hd = T.res(int(TEX["deck"] * PLATE_D / PLATE_W))
    u, v = T.grid(Wd, Hd)
    x = (u - 0.5) * PLATE_W
    y = (v - 0.5) * PLATE_D
    f = T.fbm(u, v, 6, 4, 5, 51)
    peel = T.fbm(u, v, 300, 180, 2, 52)
    rc = np.sqrt((x - C.x) ** 2 + (y - C.y) ** 2)
    # dust/grime collects at plate edges and in a ring just outside the platter
    ex = np.minimum(PLATE_W / 2 - np.abs(x), PLATE_D / 2 - np.abs(y))
    edge = np.exp(-ex / 0.006)
    ring = np.exp(-((rc - 0.081) / 0.004) ** 2)
    yel = T.smoothstep(-0.3, 0.6, T.fbm(u, v, 3, 2, 3, 56))
    base = T.ramp(np.clip(0.55 + 0.35 * f, 0, 1), [(0, "#d6c8a6"), (1, "#eadfc2")])
    base = T.lerp(base, T.srgb("#d2bb8a"), yel * 0.35)
    base = T.lerp(base, T.srgb("#9a876a"), np.clip(edge * 0.6 + ring * 0.3, 0, 1))
    sc = T.scratches(u, v, 140, 53, length=(0.01, 0.08), width_px=1.0)
    sw = T.scratches(u, v, 40, 54, length=(0.05, 0.2), width_px=1.5)
    base = T.lerp(base, base * 0.85, sc * 0.5)
    ink = T.load_png(os.path.join(art_dir, "deck_print.png"))
    if ink.shape[:2] != (Hd, Wd):
        ink = _resize(ink, Hd, Wd)
    a = ink[..., 3]
    base = T.lerp(base, T.to_linear(ink[..., :3]), a * (1 - 0.5 * sc))
    th = np.arctan2(y - C.y, x - C.x)
    arcs = T.smoothstep(0.55, 0.9, T.vnoise((th / (2 * math.pi)) % 1.0, np.clip(rc / 0.25, 0, 1), 360, 260, 57))
    arcs = arcs * T.smoothstep(0.082, 0.09, rc) * T.smoothstep(0.14, 0.10, rc)
    rest_d = np.sqrt((x - 0.12) ** 2 + (y + 0.035) ** 2)
    arcs = np.maximum(arcs, T.smoothstep(0.6, 0.9, T.vnoise(u, v, 900, 30, 58)) * np.exp(-(rest_d / 0.014) ** 2))
    chips = np.zeros_like(u)
    for (cx, cy, rr_) in ((PLATE_W / 2 - 0.012, PLATE_D / 2 - 0.004, 0.0016), (-PLATE_W / 2 + 0.004, -PLATE_D / 2 + 0.011, 0.0012), (0.10, -PLATE_D / 2 + 0.003, 0.001)):
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) * (1 + 0.35 * T.vnoise(u, v, 300, 180, 59))
        chips = np.maximum(chips, T.smoothstep(rr_, rr_ * 0.6, d))
    smudge = np.zeros_like(u)
    for kx, ky, rad in ((SPEED_KNOB.x, SPEED_KNOB.y, 0.03), (VOLUME_KNOB.x, VOLUME_KNOB.y, 0.03), (CUE.x, CUE.y, 0.025), (0.12, -0.06, 0.03)):
        smudge += np.exp(-((x - kx) ** 2 + (y - ky) ** 2) / rad ** 2)
    prints = T.smoothstep(0.1, 0.5, T.fbm(u, v, 60, 36, 3, 55)) * np.clip(smudge, 0, 1)
    base = T.lerp(base, base * 0.8, prints * 0.75)
    base = T.lerp(base, base * 0.9, arcs * 0.35)
    base = T.lerp(base, T.srgb("#55504a"), chips)
    rough = 0.30 + 0.08 * f + 0.25 * sc + 0.1 * sw + 0.12 * edge + 0.1 * a + 0.22 * prints + 0.2 * arcs - 0.1 * chips
    h = peel * 0.0000025 - sc * 0.000006 - sw * 0.000004 + a * 0.000004 - arcs * 0.000003 - chips * 0.00003
    nrm = T.height_to_normal(h.astype(np.float32), PLATE_W / Wd, PLATE_D / Hd, wrap=False)
    return T.pbr("MAT_deck_enamel", base=base, rough=np.clip(rough, 0.18, 0.9).astype(np.float32), normal=nrm, coat=0.15, coat_rough=0.25)


def _resize(a, H, W):
    yi = (np.arange(H) * a.shape[0] / H).astype(int)
    xi = (np.arange(W) * a.shape[1] / W).astype(int)
    return a[yi][:, xi]


def vinyl_material():
    N = T.res(TEX["vinyl"])
    u, v = T.grid(N, N)
    x = (u - 0.5) * 2 * REC_R
    y = (v - 0.5) * 2 * REC_R
    r = np.sqrt(x * x + y * y)
    th = np.arctan2(y, x)
    pitch = 0.00045
    band = (r > GROOVE_IN) & (r < GROOVE_OUT)
    # programme loudness modulates groove width -> visible light/dark bands
    loud = 0.55 + 0.45 * T.vnoise(np.clip((r - GROOVE_IN) / (GROOVE_OUT - GROOVE_IN), 0, 1), u * 0, 140, 1, 61)
    loud = np.clip(loud, 0.1, 1)
    ph = (r / pitch) % 1.0
    wall = np.abs(ph - 0.5) * 2
    groove_h = -(0.5 + 0.5 * np.cos(2 * np.pi * ph)) * 0.000012 * loud
    # fine wiggle (the music) as tiny angular wobble of the walls
    wig = 0.0
    h = np.where(band, groove_h + wig, 0.0)
    # lead-in / run-out spirals: a few wide, smooth turns
    gaps = np.zeros_like(r, dtype=bool)
    for rg in ():                                # (silent bands read as "toy rings" to critics; a single has none)
        gaps |= np.abs(r - rg) < 0.0005
    h = np.where(gaps, 0.0, h)
    band = band & ~gaps
    lead = (r >= GROOVE_OUT) & (r < GROOVE_OUT + 0.0016)
    run = (r <= GROOVE_IN) & (r > 0.0495)
    h = np.where(lead | run, -0.00003 * T.smoothstep(0.4, 0.5, np.abs(((r / 0.0012) % 1) - 0.5) * 2), h)
    dust = T.smoothstep(0.96, 1.0, T.vnoise(u, v, 500, 500, 62) * 0.5 + 0.5)
    sc = T.scratches(u, v, 35, 63, length=(0.02, 0.12), width_px=1.0)
    nrm = T.height_to_normal(h.astype(np.float32), 2 * REC_R / N, 2 * REC_R / N, wrap=False)
    rough = np.where(band, 0.34 - 0.06 * loud, 0.14) + 0.3 * dust + 0.25 * sc
    base = np.broadcast_to(T.srgb("#0c0b0b"), (N, N, 3)).copy()
    base = T.lerp(base, T.srgb("#3a3632"), dust * 0.5 + sc * 0.2)
    return T.pbr("VINYL_record", base=base, rough=np.clip(rough, 0.08, 0.9).astype(np.float32), normal=nrm, spec=0.5,
                 extras={"groove_in": GROOVE_IN, "groove_out": GROOVE_OUT, "record_r": REC_R})


def label_material(art_dir):
    lab = T.load_png(os.path.join(art_dir, "label.png"))
    base = T.to_linear(lab[..., :3])
    N = base.shape[0]
    u, v = T.grid(N, N)
    fib = T.fbm(u, v, 40, 40, 4, 71)
    h = fib * 0.000006
    rough = np.clip(0.72 + 0.08 * fib, 0.5, 0.95).astype(np.float32)
    return T.pbr("PAPER_label", base=base, rough=rough, normal=T.height_to_normal(h.astype(np.float32), 2 * LABEL_R / N, 2 * LABEL_R / N))


def bakelite(name, col, seed, rough=0.28):
    N = T.res(256)
    u, v = T.grid(N, N)
    f = T.fbm(u, v, 4, 4, 4, seed)
    base = T.ramp(np.clip(0.5 + 0.4 * f, 0, 1), [(0, col[0]), (1, col[1])])
    return T.pbr(name, base=base, rough=np.clip(rough + 0.1 * f, 0.1, 0.9).astype(np.float32), coat=0.3, coat_rough=0.15)


def leather_tile(name):
    N = T.res(512)
    u, v = T.grid(N, N)
    f1, f2, _ = T.worley(u, v, 40, 40, seed=81)
    crease = T.smoothstep(0.1, 0.0, f2 - f1)
    f = T.fbm(u, v, 4, 4, 5, 82)
    base = T.ramp(np.clip(0.5 + 0.45 * f, 0, 1), [(0, "#3e2414"), (0.6, "#6a3e22"), (1, "#8a5630")]) * (1 - 0.25 * crease[..., None])
    rough = np.clip(0.5 + 0.1 * f + 0.15 * crease, 0.3, 0.9).astype(np.float32)
    h = (-crease * 0.00003 + f * 0.00002).astype(np.float32)
    return T.pbr(name, base=base, rough=rough, normal=T.height_to_normal(h, 0.04 / N, 0.04 / N), sheen=0.2)


def strap_leather(name, shape, length):
    """Unique handle texture: u around the strap section, v along it. Saddle stitch along both
    long edges of the front and back faces, darker painted edges."""
    a_ = [p[0] for p in shape] + [shape[0][0]]
    b_ = [p[1] for p in shape] + [shape[0][1]]
    pl = G.arclen(list(zip(a_, b_)))
    Wd, Hd = T.res(256), T.res(512)
    u, v = T.grid(Wd, Hd)
    A = np.interp(u * pl[-1], pl, a_)
    Bv = np.interp(u * pl[-1], pl, b_)
    hb = max(abs(x) for x in b_)
    ha = max(abs(x) for x in a_)
    f1, f2, _ = T.worley(u, v, pl[-1] / 0.0011, length / 0.0011, seed=91)
    crease = T.smoothstep(0.1, 0.0, f2 - f1)
    f = T.fbm(u, v, 3, 6, 5, 92)
    edge = T.smoothstep(hb - 0.0016, hb - 0.0004, np.abs(Bv))
    vm = v * length
    ph = (vm % 0.0028) / 0.0028
    dash = T.smoothstep(0.0, 0.1, ph) * T.smoothstep(0.75, 0.62, ph)
    row = np.exp(-((np.abs(Bv) - (hb - 0.0022)) / 0.00035) ** 2) * (np.abs(A) > ha - 0.0008)
    st = row * dash
    wearm = T.smoothstep(0.3, 0.8, T.fbm(u, v, 2, 4, 3, 93) + 0.6 * np.exp(-((vm - length / 2) / (length * 0.25)) ** 2))
    base = T.ramp(np.clip(0.5 + 0.45 * f, 0, 1), [(0, "#3a2012"), (0.6, "#5e361c"), (1, "#7a4a28")]) * (1 - 0.22 * crease[..., None])
    base = T.lerp(base, T.srgb("#8a5a34"), wearm * 0.35)
    base = T.lerp(base, T.srgb("#24140c"), edge * 0.8)
    base = T.lerp(base, T.srgb("#d8c49c"), st)
    rough = np.clip(0.55 + 0.1 * f + 0.12 * crease - 0.2 * wearm + 0.15 * st, 0.25, 0.9).astype(np.float32)
    h = (-crease * 0.00003 + f * 0.00002 - row * 0.00008 + st * 0.00012).astype(np.float32)
    return T.pbr(name, base=base, rough=rough, normal=T.height_to_normal(h, pl[-1] / Wd, length / Hd))


# ================================================================== geometry builders

def piping(name, rr, inset, z, r, mat, parent, lid_local=False):
    pts, nrm = rr.ring(inset)
    path = [Vector((p[0], p[1], z)) for p in pts]
    ob = G.sweep(name, path, G.circle2d(r, 6), parent=parent, cap=False)
    G.uv_transform(ob, 1 / 0.08, 1 / 0.08)
    G.set_mat(ob, mat)
    return ob


def corner_caps(name, rr, z0, z1, down, mat, parent, rivet_mat):
    """Brass corner caps: an outset shell over the rounded corner, trimmed by a sphere."""
    fine = G.RRect(CW, CD, RC, corner_seg=8, step=0.005)
    out = []
    o = 0.0009
    for ci, (a, b) in enumerate(fine.corner_ranges()):
        ext = int(0.030 / 0.005)
        prof = [(0.0075, z0 - o * down), (-o, z0 - o * down), (-o, z1)]
        prof = G.fillet(prof, [0, 0.0059, 0], 4)
        if down < 0:
            prof = prof[::-1]
        ob, _, _ = G.loft_rrect(f"{name}_{ci}", fine, prof, parent=parent, idx=(max(0, a - ext), b + ext))
        G.orient_outward(ob, Vector((0, 0, z0 + down * 0.04)))
        sol = ob.modifiers.new("s", "SOLIDIFY")
        sol.thickness = 0.0008
        sol.offset = -1
        sol.use_even_offset = True
        G.apply_mods(ob)
        cx = (CW / 2 - RC) * (1 if ci in (0, 1) else -1)
        cy = (CD / 2 - RC) * (1 if ci in (1, 2) else -1)
        cxo = cx + RC * 0.7071 * (1 if ci in (0, 1) else -1)
        cyo = cy + RC * 0.7071 * (1 if ci in (1, 2) else -1)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0235, segments=28, ring_count=14, location=(cxo, cyo, z0))
        sph = bpy.context.active_object
        sph.parent = parent  # boolean works in world space: share the cap's parent frame
        G.boolean(ob, sph, "INTERSECT")
        G.smooth_by_angle(ob, 50)
        G.planar_uv(ob, 1 / 0.07)
        G.set_mat(ob, mat)
        out.append(ob)
        # two rivets on the side faces
        for sx, sy in ((1, 0), (0, 1)):
            nx = (1 if ci in (0, 1) else -1)
            ny = (1 if ci in (1, 2) else -1)
            if sx:
                pos = Vector((nx * (CW / 2 + o + 0.0006), cy - ny * 0.004, z0 + down * 0.0075))
                rot = Euler((0, math.pi / 2 * nx, 0))
            else:
                pos = Vector((cx - nx * 0.004, ny * (CD / 2 + o + 0.0006), z0 + down * 0.0075))
                rot = Euler((-math.pi / 2 * ny, 0, 0))
            rv = G.lathe(f"{name}_{ci}_rivet{sx}", G.fillet([(0, 0.0007), (0.0016, 0.0007), (0.0019, 0.0), (0, 0)], [0, 0.0006, 0, 0], 4), seg=20, parent=parent)
            rv.data.transform(rot.to_matrix().to_4x4())
            rv.location = pos
            G.set_mat(rv, rivet_mat)
    return out


def knob(name, parent, loc, mats, h=0.0105, r=KNOB_R, pointer=True):
    prof = G.fillet([(0.0, h), (r - 0.0006, h), (r, h - 0.001), (r, 0.0012), (r + 0.0012, 0.0004), (r + 0.0012, 0.0), (0.0, 0.0)], [0, 0.0015, 0.0005, 0.0004, 0.0003, 0, 0], 3)
    ob = G.lathe(name, prof, seg=SEG["knob"], parent=parent,
                 radial_fn=lambda th, rr, z: rr + (0.00045 * max(0.0, math.cos(th * 24)) ** 0.5 if 0.0016 < z < h - 0.0013 and rr > r - 1e-4 else 0))
    ob.location = (loc.x, loc.y, ZD)
    G.uv_transform(ob, 1.0, 1 / 0.02)
    G.set_mat(ob, mats["ivory"])
    cap = G.lathe(name + "_cap", G.fillet([(0.0, 0.0012), (0.0055, 0.0012), (0.0062, 0.0), (0, 0)], [0, 0.0006, 0, 0], 3), seg=32, parent=ob)
    cap.location = (0, 0, h - 0.0002)
    G.set_mat(cap, mats["chrome"])
    if pointer:
        p = G.rbox(name + "_ptr", 0.0012, 0.0068, 0.0006, bevel=0.0002, segs=2, parent=ob, loc=(0, r - 0.0042, h + 0.0001))
        G.set_mat(p, mats["maroon"])
    return ob


def build():
    G.reset()
    art_dir = os.path.join(REPO, "assets", "build", "record_player_art")
    spec = dict(label_r=LABEL_R, hole_r=HOLE_R, plate_w=PLATE_W, plate_d=PLATE_D, speed_knob=list(SPEED_KNOB),
                volume_knob=list(VOLUME_KNOB), knob_r=KNOB_R, lamp=list(LAMP), mark=list(MARK), cue=list(CUE))
    subprocess.check_call(["python3", os.path.join(REPO, "tools", "blender", "music_lib_art.py"), "--out", art_dir, "--spec", json.dumps(spec)])

    global GRAIN
    GRAIN = grain_normal()
    root = G.empty("record_player", G.W(*WORLD), size=0.05)

    # ---------------- materials
    red_stops = list(zip((0, 0.5, 1), PALETTE["tolex_a"]))
    red_wear = [(0, "#5a3a30"), (1, "#7a5e50")]   # worn tolex: duller, desaturated, not pink
    cream_stops = list(zip((0, 0.5, 1), PALETTE["tolex_b"]))
    cream_wear = [(0, "#9a8a6c"), (1, "#c2b494")]
    thread_red = [(0, "#b8a682"), (1, "#cdbd98")]
    thread_cream = [(0, "#5a1a16"), (1, "#7a2a22")]
    M = {}
    M["red_tile"] = tolex_tile("MAT_tolex_red_tile", red_stops, 11)
    M["cream_tile"] = tolex_tile("MAT_tolex_cream_tile", cream_stops, 12)
    M["chrome"] = metal_tile("MAT_chrome", "#e4e6e9", 0.12, 0.2, 21)
    M["alu"] = metal_tile("MAT_alu_platter", "#b8b6b2", 0.36, 0.12, 22, brushed=True)
    M["brass"] = metal_tile("MAT_brass", "#b89a68", 0.40, 0.3, 23, tarnish="#5a4626", brushed=True)

    M["ivory"] = bakelite("MAT_bakelite_ivory", ("#d8ccb0", "#e8dec6"), 31)
    M["black"] = bakelite("MAT_black", ("#0e0d0c", "#1a1816"), 32, rough=0.42)
    M["maroon"] = T.pbr("MAT_red_paint", base="#7a1c14", rough=0.4)
    M["rubber"] = M["black"]
    M["rubber_mat"] = M["black"]
    M["steel_dark"] = M["black"]
    M["grille"] = grille_cloth_v2("MAT_grille_cloth", CW - 2 * LIP - 0.0016, CD - 2 * LIP - 0.0016)
    M["leather"] = leather_tile("MAT_leather_tile")
    M["deck"] = deck_material(art_dir)
    M["vinyl"] = vinyl_material()
    M["label"] = label_material(art_dir)
    M["lamp"] = T.pbr("LAMP_pilot", base="#3a0e08", rough=0.15, emissive="#ff5a1e", emissive_strength=0.0, spec=0.6,
                      extras={"on_strength": 6.0})
    M["cart"] = M["black"]
    M["stylus_tab"] = M["maroon"]

    # ---------------- case base
    rr = G.RRect(CW, CD, RC, corner_seg=SEG["rrect_corner"], step=SEG["rrect_step"])
    prof = G.fillet([(0.012, ZB), (0.0, ZB), (0.0, ZT), (LIP, ZT), (LIP, ZD - 0.006)], [0, 0.005, 0.004, 0.0012, 0], SEG["fillet"])
    base, Ut, Vt = G.loft_rrect("case_shell", rr, prof, parent=root)
    G.orient_outward(base, Vector((0, 0, ZT * 0.5)))
    vl = G.arclen(prof)
    # v of the bottom and top rolled edges (middle of each fillet)
    zs = [p[1] for p in prof]
    i_top = next(i for i, p in enumerate(prof) if p[1] > ZT - 0.0005)
    v_top, v_bot = vl[i_top], vl[SEG["fillet"] // 2 + 1]
    u_corn = [((a + b) / 2) * 0 for a, b in []]
    outer = rr.ring(0)[0]
    ul = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(outer, axis=0), axis=1))])
    u_corn = [float((ul[a] + ul[b]) / 2) for a, b in rr.corner_ranges()]
    M["red"] = tolex_strip("MAT_tolex_red", Ut, Vt, red_stops, red_wear, [v_bot, v_top], u_corn, [v_top - 0.0065, v_bot + 0.0065], thread_red, 41)
    G.uv_transform(base, 1 / Ut, 1 / Vt)
    G.set_mat(base, M["red"])
    bottom = G.rrect_cap("case_bottom", rr, 0.012, ZB, parent=root, up=False, uv_fn=lambda x, y: (x / 0.08, y / 0.08))
    G.set_mat(bottom, M["red_tile"])
    piping("case_piping_top", rr, 0.0011, ZT - 0.0011, 0.0019, M["cream_tile"], root)
    piping("case_piping_bot", rr, 0.0011, ZB + 0.0011, 0.0019, M["cream_tile"], root)
    corner_caps("case_cap", rr, ZB, ZB + 0.024, 1, M["brass"], root, M["brass"])
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        f = G.lathe(f"case_foot_{i}", G.fillet([(0.0, ZB), (0.0085, ZB), (0.0085, 0.0008), (0.0075, 0.0), (0.0, 0.0)], [0, 0.0005, 0.0006, 0, 0], 3), seg=16, parent=root)
        f.location = (sx * (CW / 2 - 0.032), sy * (CD / 2 - 0.030), 0)
        G.set_mat(f, M["rubber"])

    # latches (case half; the lid half rides up with the lid)
    for i, sx in enumerate((-1, 1)):
        x = sx * 0.098
        # draw-bolt suitcase latch: domed back plate, hinged lever (folded down while the lid is open)
        y0 = -CD / 2
        plate = [(x - 0.0105 + 0.021 * a, y0, ZT - 0.034 + 0.030 * b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        pl = G.rbox(f"latch_plate_{i}", 0.021, 0.0016, 0.030, bevel=0.0007, parent=root, loc=(x, y0 - 0.0008, ZT - 0.019))
        G.set_mat(pl, M["brass"])
        dome = G.rbox(f"latch_dome_{i}", 0.015, 0.0022, 0.021, bevel=0.0011, segs=4, parent=root, loc=(x, y0 - 0.0020, ZT - 0.0185))
        G.set_mat(dome, M["brass"])
        lever_path = [Vector((x, y0 - 0.0034 - 0.0016 * math.sin(math.pi * t), ZT - 0.0305 + 0.0215 * t)) for t in np.linspace(0, 1, 10)]
        cl = G.sweep(f"latch_clasp_{i}", lever_path, G.rrect2d(0.0018, 0.0105, 0.0007, 3), parent=root)
        G.set_mat(cl, M["brass"])
        bt = G.lathe(f"latch_button_{i}", G.fillet([(0, 0.0012), (0.0022, 0.0011), (0.0026, 0.0), (0, 0)], [0, 0.0008, 0, 0], 4), seg=24, parent=root)
        bt.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
        bt.location = (x, y0 - 0.0030, ZT - 0.0185)
        G.set_mat(bt, M["chrome"])
        del plate
        for rx, rz in ((-0.0078, -0.0135), (0.0078, -0.0135), (-0.0078, 0.0115), (0.0078, 0.0115)):
            rv = G.lathe(f"latch_rivet_{i}_{rx}_{rz}", G.fillet([(0, 0.0006), (0.0009, 0.0005), (0.0011, 0), (0, 0)], [0, 0.0004, 0, 0], 3), seg=10, parent=root)
            rv.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
            rv.location = (x + rx, y0 - 0.0016, ZT - 0.019 + rz)
            G.set_mat(rv, M["brass"])
        kh = G.lathe(f"latch_keyhole_{i}", [(0, 0.0002), (0.0011, 0.0002), (0.0011, 0), (0, 0)], seg=12, parent=root)
        kh.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
        kh.location = (x, y0 - 0.0031, ZT - 0.0255)
        G.set_mat(kh, M["black"])
        ks = G.rbox(f"latch_keyslot_{i}", 0.0008, 0.0003, 0.0024, bevel=0.0001, segs=1, parent=root, loc=(x, y0 - 0.00315, ZT - 0.0270))
        G.set_mat(ks, M["black"])
        hook = G.sweep(f"latch_hook_{i}", [Vector((x - 0.005, -CD / 2 - 0.0035, ZT - 0.009)), Vector((x - 0.005, -CD / 2 - 0.0042, ZT - 0.0045)),
                                           Vector((x, -CD / 2 - 0.0045, ZT - 0.0028)), Vector((x + 0.005, -CD / 2 - 0.0042, ZT - 0.0045)),
                                           Vector((x + 0.005, -CD / 2 - 0.0035, ZT - 0.009))], G.circle2d(0.0008, 8), parent=root)
        G.set_mat(hook, M["brass"])
        pin = G.lathe(f"latch_pin_{i}", [(0, 0.008), (0.0012, 0.008), (0.0012, 0.0), (0, 0.0)], seg=16, parent=root)
        pin.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -0.004)))
        pin.location = (x, -CD / 2 - 0.0042, ZT - 0.028)
        G.set_mat(pin, M["brass"])

    # carry handle on the front face: brass mounts + D-rings + leather strap hanging
    for i, sx in enumerate((-1, 1)):
        x = sx * 0.042
        mnt = G.rbox(f"handle_mount_{i}", 0.014, 0.0035, 0.012, bevel=0.0012, parent=root, loc=(x, -CD / 2 - 0.0017, 0.060))
        G.set_mat(mnt, M["brass"])
        for sz in (-1, 1):
            sc = G.lathe(f"handle_screw_{i}_{sz}", G.fillet([(0, 0.0006), (0.0012, 0.0006), (0.0014, 0), (0, 0)], [0, 0.0004, 0, 0], 3), seg=16, parent=root)
            sc.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
            sc.location = (x, -CD / 2 - 0.0035, 0.060 + sz * 0.0032)
            G.set_mat(sc, M["chrome"])
        ring_pts = [Vector((x + sx * 0.0035 * math.cos(a), -CD / 2 - 0.0042 - 0.0018 * math.sin(a), 0.0575 - 0.0085 * math.sin(a))) for a in np.linspace(0, math.pi, 12)]
        ring = G.sweep(f"handle_ring_{i}", ring_pts, G.circle2d(0.0011, 8), parent=root)
        G.set_mat(ring, M["brass"])
    strap = []
    for t in np.linspace(0, 1, 28):
        x = -0.040 + 0.080 * t
        sag = math.sin(math.pi * t)
        strap.append(Vector((x, -CD / 2 - 0.0062 - 0.0030 * sag, 0.049 - 0.016 * sag ** 0.8)))
    shape = G.rrect2d(0.0048, 0.0150, 0.0018)
    st = G.sweep("handle_strap", strap, shape, parent=root)
    perim = G.arclen(shape + [shape[0]])[-1]
    slen = sum((b - a).length for a, b in zip(strap, strap[1:]))
    G.uv_transform(st, 1 / perim, 1 / slen)
    M["strap"] = strap_leather("MAT_leather_strap", shape, slen)
    G.set_mat(st, M["strap"])
    for i, sx in enumerate((-1, 1)):
        kp = G.rbox(f"handle_keeper_{i}", 0.011, 0.0068, 0.0165, bevel=0.0018, segs=3, parent=root, loc=(sx * 0.0405, -CD / 2 - 0.0060, 0.0505))
        G.uv_transform(kp, 3.0, 3.0, 0.35, 0.5)   # sample the plain leather middle of the strap texture
        G.set_mat(kp, M["strap"])
        for sz in (-1, 1):
            rv = G.lathe(f"handle_keeper_rivet_{i}_{sz}", G.fillet([(0, 0.0007), (0.0011, 0.0006), (0.0013, 0), (0, 0)], [0, 0.0005, 0, 0], 3), seg=12, parent=root)
            rv.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
            rv.location = (sx * 0.0405, -CD / 2 - 0.0094, 0.0505 + sz * 0.0042)
            G.set_mat(rv, M["brass"])

    # continuous piano hinge along the back: knuckled barrel + case leaf with screws
    HL = CW - 2 * RC - 0.012
    kn = []
    nk = int(HL / 0.009)
    for k in range(nk + 1):
        z = HL * k / nk
        kn += [(0.00205, z), (0.0023, z + 0.0005)] if 0 < k < nk else [(0.0023, z)]
    br = G.lathe("hinge_barrel", [(0.0, 0.0)] + kn + [(0.0, HL)], seg=16, parent=root)
    br.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -HL / 2)))
    br.location = (0, CD / 2 + 0.0025, ZT + 0.0025)
    G.set_mat(br, M["brass"])
    lf = G.rbox("hinge_leaf_case", HL, 0.0010, 0.0105, bevel=0.0003, segs=2, parent=root, loc=(0, CD / 2 + 0.0005, ZT - 0.0035))
    G.set_mat(lf, M["brass"])
    for k in range(7):
        sc = G.lathe(f"hinge_screw_{k}", G.fillet([(0, 0.0005), (0.0009, 0.0005), (0.0011, 0), (0, 0)], [0, 0.0004, 0, 0], 3), seg=10, parent=root)
        sc.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X"))
        sc.location = (-HL / 2 + 0.01 + (HL - 0.02) * k / 6, CD / 2 + 0.0010, ZT - 0.0050)
        G.set_mat(sc, M["chrome"])

    # ---------------- deck plate
    dprof = G.fillet([(LIP + 0.0023, ZD), (LIP + 0.0008, ZD - 0.0006), (LIP + 0.0008, ZD - 0.0035)], [0, 0.0006, 0], 4)
    drim, _, _ = G.loft_rrect("deck_plate_edge", rr, dprof, parent=root)
    G.orient_outward(drim, Vector((0, 0, ZD - 0.02)))
    G.set_mat(drim, M["deck"])
    G.planar_uv(drim, 1.0)
    G.uv_transform(drim, 1 / PLATE_W, 1 / PLATE_D, 0.5, 0.5)
    deck = G.rrect_cap("deck_plate", rr, LIP + 0.0023, ZD, parent=root, up=True,
                       uv_fn=lambda x, y: (x / PLATE_W + 0.5, y / PLATE_D + 0.5))
    G.set_mat(deck, M["deck"])
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        s = G.lathe(f"deck_screw_{i}", G.fillet([(0, 0.0009), (0.0022, 0.0009), (0.0025, 0.0), (0, 0)], [0, 0.0008, 0, 0], 4), seg=24, parent=root)
        s.location = (sx * (PLATE_W / 2 - 0.0065), sy * (PLATE_D / 2 - 0.0065), ZD)
        s.rotation_euler = (0, 0, 0.3 + i)
        slot = G.rbox(f"deck_screw_slot_{i}", 0.0036, 0.0005, 0.0010, bevel=0.0001, segs=1, parent=s, loc=(0, 0, 0.0009))
        G.set_mat(slot, M["steel_dark"])
        G.set_mat(s, M["chrome"])

    # ---------------- platter (spins)
    boss = G.lathe("platter_boss", G.fillet([(0, 0.004), (0.020, 0.004), (0.022, 0.0), (0, 0)], [0, 0.001, 0, 0], 4), seg=48, parent=root)
    boss.location = (C.x, C.y, ZD)
    G.set_mat(boss, M["steel_dark"])
    rp_platter = G.empty("rp_platter", (C.x, C.y, ZD), parent=root)
    pprof = G.fillet([(0.0, 0.0042), (0.074, 0.0042), (0.0805, 0.0058), (0.0835, 0.0085), (0.0835, 0.0148), (0.0805, 0.0155), (0.0, 0.0155)],
                     [0, 0.002, 0.0015, 0.0008, 0.0008, 0, 0], 3)
    plat = G.lathe("platter", pprof, seg=SEG["platter"], parent=rp_platter,
                   radial_fn=lambda th, r, z: r + (0.00025 if (0.0095 < z < 0.0135 and r > 0.0834 and math.cos(th * 48) > 0.6) else 0))
    G.uv_transform(plat, 1.0, 1 / 0.03)
    G.set_mat(plat, M["alu"])
    mprof = [(0.0055, 0.0155)]
    for k in range(12):
        r = 0.0060 + (0.0798 - 0.0060) * k / 11
        mprof.append((r, Z_MAT - (0.0003 if k % 2 else 0.0)))
    mprof += [(0.0805, Z_MAT - 0.0005), (0.0805, 0.0155), (0.0055, 0.0155)]
    mat_ob = G.lathe("platter_mat", mprof, seg=48, parent=rp_platter, smooth=True)
    G.set_mat(mat_ob, M["rubber_mat"])
    # 45 rpm "spider" adapter: a low red puck that fills the 38 mm hole, three raised spokes,
    # sitting on the standard 7.2 mm chrome spindle
    zt = Z_MAT + Z_LABEL + 0.0007
    hub = G.lathe("platter_hub", G.fillet([(0.0, zt), (0.0172, zt), (0.0186, zt - 0.0009), (0.0187, Z_MAT + 0.0001), (0.0, Z_MAT + 0.0001)],
                                          [0, 0.0009, 0.0004, 0, 0], 3), seg=64, parent=rp_platter)
    G.set_mat(hub, M["maroon"])
    for k in range(3):
        a = math.radians(90 + 120 * k)
        sp = G.rbox(f"platter_hub_spoke_{k}", 0.0105, 0.0030, 0.0012, bevel=0.0005, segs=2, parent=rp_platter,
                    loc=(0.0105 * math.cos(a), 0.0105 * math.sin(a), zt + 0.0004), rot=(0, 0, a))
        G.set_mat(sp, M["maroon"])
    nub = G.lathe("platter_hub_nub", G.fillet([(0, zt + 0.0080), (0.0030, zt + 0.0075), (0.0036, zt + 0.0060), (0.0036, zt - 0.001), (0.0, zt - 0.001)],
                                              [0, 0.0018, 0.0006, 0, 0], 4), seg=24, parent=rp_platter)
    G.set_mat(nub, M["chrome"])
    # record
    rprof = G.fillet([
        (HOLE_R, Z_MAT + 0.0003), (HOLE_R, Z_MAT + Z_LABEL - 0.0002), (HOLE_R + 0.0004, Z_MAT + Z_LABEL),
        (0.0480, Z_MAT + Z_LABEL), (0.0496, Z_MAT + Z_GROOVE), (0.0842, Z_MAT + Z_GROOVE + 0.00005),
        (0.0856, Z_MAT + 0.0017), (REC_R, Z_MAT + 0.0011), (REC_R, Z_MAT + 0.0005), (0.0856, Z_MAT),
        (0.0842, Z_MAT + 0.0002), (0.0496, Z_MAT + 0.0003), (0.0480, Z_MAT), (HOLE_R + 0.0004, Z_MAT), (HOLE_R, Z_MAT + 0.0003)],
        [0, 0, 0.0002, 0, 0.0004, 0, 0.0006, 0.0004, 0.0004, 0.0006, 0, 0.0004, 0, 0.0002, 0], 2)
    rec = G.lathe("record", rprof, seg=SEG["record"], parent=rp_platter, uv="planar")
    G.uv_transform(rec, 1 / (2 * REC_R), 1 / (2 * REC_R), 0.5, 0.5)
    G.set_mat(rec, M["vinyl"])
    lab = G.lathe("record_label", [(LABEL_R, Z_MAT + Z_LABEL + 0.00004), (HOLE_R + 0.0005, Z_MAT + Z_LABEL + 0.00004)], seg=96, parent=rp_platter, uv="planar")
    G.uv_transform(lab, 1 / (2 * LABEL_R), 1 / (2 * LABEL_R), 0.5, 0.5)
    G.set_mat(lab, M["label"])
    lab.data.shade_flat()
    # the lathe of a top-facing annulus must face +z
    lab.data.update()
    if sum(p.normal.z for p in lab.data.polygons) < 0:
        G.flip(lab)

    # ---------------- tonearm
    tb = G.lathe("tonearm_base", G.fillet([(0, ZD + 0.016), (0.0115, ZD + 0.016), (0.0135, ZD + 0.0145), (0.0135, ZD + 0.0055), (0.0165, ZD + 0.004), (0.0170, ZD), (0, ZD)],
                                           [0, 0.0012, 0.0008, 0.001, 0.0008, 0, 0], 3), seg=64, parent=root)
    tb.location = (P.x, P.y, 0)
    G.set_mat(tb, M["ivory"])
    ring = G.lathe("tonearm_base_ring", G.fillet([(0.0138, ZD + 0.0062), (0.0172, ZD + 0.0050), (0.0175, ZD), (0.0138, ZD), (0.0138, ZD + 0.0062)], [0, 0.0008, 0, 0, 0], 4), seg=64, parent=root)
    ring.location = (P.x, P.y, 0)
    G.set_mat(ring, M["chrome"])
    rp_tonearm = G.empty("rp_tonearm", (P.x, P.y, Z_TURRET), parent=root)
    rp_tonearm.rotation_euler = (0, 0, REST_YAW)
    zl = Z_ARM - Z_TURRET
    yoke = G.lathe("tonearm_yoke", G.fillet([(0, 0.0045), (0.0095, 0.0045), (0.0105, 0.0), (0, 0)], [0, 0.001, 0, 0], 4), seg=48, parent=rp_tonearm)
    G.set_mat(yoke, M["chrome"])
    for sx in (-1, 1):
        ch = G.rbox(f"tonearm_fork_{'L' if sx < 0 else 'R'}", 0.0022, 0.0090, zl + 0.004, bevel=0.0008, parent=rp_tonearm, loc=(sx * 0.0052, 0, (zl + 0.004) / 2 + 0.002))
        G.set_mat(ch, M["chrome"])
    axle = G.lathe("tonearm_axle", [(0, 0.0128), (0.0012, 0.0128), (0.0012, 0.0), (0, 0.0)], seg=16, parent=rp_tonearm)
    axle.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -0.0064)))
    axle.location = (0, 0, zl)
    G.set_mat(axle, M["steel_dark"])
    for sx in (-1, 1):   # visible bearing caps on the yoke so the arm clearly hangs on a pin
        bc = G.lathe(f"tonearm_bearing_{'L' if sx < 0 else 'R'}", G.fillet([(0, 0.0016), (0.0019, 0.0014), (0.0022, 0.0), (0, 0)], [0, 0.0008, 0, 0], 3), seg=20, parent=rp_tonearm)
        bc.data.transform(Matrix.Rotation(sx * math.pi / 2, 4, "Y"))
        bc.location = (sx * 0.0063, 0, zl)
        G.set_mat(bc, M["chrome"])
    rp_lift = G.empty("rp_tonearm_lift", (0, 0, zl), parent=rp_tonearm)
    # headshell aligned to the groove tangent at mid-record (offset angle)
    psi = YAW_MID
    nw = needle_at(psi)
    radial = (nw - C).normalized()
    tang = Vector((-radial.y, radial.x))            # clockwise motion direction (either sign)
    # express in arm-local frame (undo yaw), pick the sign that points back toward the pivot
    cs, sn = math.cos(-psi), math.sin(-psi)
    tl = Vector((tang.x * cs - tang.y * sn, tang.x * sn + tang.y * cs))
    if tl.y < 0:
        tl = -tl
    offset_angle = math.atan2(-tl.x, tl.y)          # rotation about z from local +y
    tip = Vector((0.0, -ARM_L, Z_TIP - Z_ARM))
    rot_h = Matrix.Rotation(offset_angle, 4, "Z")
    def H(x, y, z):  # headshell-local -> lift-local (origin at stylus tip)
        return tip + (rot_h @ Vector((x, y, z)))
    rear = H(0, 0.026, 0.0115)
    tube_path = [Vector((0, 0.030, 0.0)), Vector((0, 0.0, 0.0)), Vector((0, -0.060, 0.0))]
    # gentle bend into the headshell rear
    for k in range(1, 9):
        t = k / 8
        a = Vector((0, -0.060, 0.0))
        b = rear
        mid = Vector((0, -0.060 - 0.022, 0.0))
        tube_path.append((1 - t) ** 2 * a + 2 * (1 - t) * t * mid + t * t * b)
    tube = G.sweep("tonearm_tube", tube_path, G.circle2d(0.0032, 20), parent=rp_lift)
    G.set_mat(tube, M["chrome"])
    collar = G.lathe("tonearm_collar", G.fillet([(0, 0.006), (0.0042, 0.006), (0.0042, 0.0), (0, 0)], [0, 0.0008, 0.0008, 0], 3), seg=32, parent=rp_lift)
    collar.data.transform(Matrix.Translation(rear) @ (Matrix.Rotation(offset_angle, 4, "Z") @ Matrix.Rotation(-math.pi / 2, 4, "X")) @ Matrix.Translation((0, 0, -0.003)))
    G.set_mat(collar, M["chrome"])
    # headshell: tapered plate + finger lift
    hs_shape = [(-0.0058, 0.030), (0.0058, 0.030), (0.0068, 0.004), (0.0045, -0.006), (-0.0045, -0.006), (-0.0068, 0.004)]
    hs_verts, hs_faces = [], []
    for z in (0.0095, 0.0120):
        for (x, y) in hs_shape:
            hs_verts.append(H(x, y, z))
    n = len(hs_shape)
    hs_faces.append(list(range(n))[::-1])
    hs_faces.append([n + i for i in range(n)])
    for i in range(n):
        j = (i + 1) % n
        hs_faces.append([i, j, n + j, n + i])
    hs = G.mesh_obj("tonearm_headshell", hs_verts, hs_faces, parent=rp_lift, smooth=False)
    bv = hs.modifiers.new("b", "BEVEL")
    bv.width = 0.0008
    bv.segments = 3
    G.apply_mods(hs)
    G.recalc(hs)
    G.smooth_by_angle(hs, 40)
    G.planar_uv(hs, 1 / 0.02)
    G.set_mat(hs, M["chrome"])
    lift_path = [H(0.0068, 0.004, 0.011), H(0.0105, 0.003, 0.0118), H(0.0135, 0.002, 0.0135), H(0.0150, 0.0015, 0.0160), H(0.0152, 0.001, 0.0172)]
    fl = G.sweep("tonearm_finger_lift", lift_path, G.rrect2d(0.0035, 0.0009, 0.0004, 2), parent=rp_lift)
    G.set_mat(fl, M["chrome"])
    cart = G.rbox("tonearm_cartridge", 0.0095, 0.0175, 0.0080, bevel=0.0008, parent=rp_lift, loc=H(0, 0.0055, 0.0055))
    cart.rotation_euler = (0, 0, offset_angle)
    G.set_mat(cart, M["cart"])
    tab = G.rbox("tonearm_stylus_tab", 0.0070, 0.0030, 0.0030, bevel=0.0006, parent=rp_lift, loc=H(0, -0.0035, 0.0028))
    tab.rotation_euler = (0, 0, offset_angle)
    G.set_mat(tab, M["stylus_tab"])
    for k, x in enumerate((-0.0025, 0.0025)):
        sc = G.lathe(f"tonearm_cart_screw_{k}", G.fillet([(0, 0.0007), (0.0011, 0.0007), (0.0012, 0), (0, 0)], [0, 0.0004, 0, 0], 3), seg=12, parent=rp_lift)
        sc.location = H(x, 0.006, 0.0120)
        G.set_mat(sc, M["chrome"])
    cant = G.sweep("tonearm_cantilever", [H(0, 0.0015, 0.0018), H(0, 0.0, 0.0002)], G.circle2d(0.00028, 8), parent=rp_lift)
    G.set_mat(cant, M["chrome"])
    sock_needle = G.empty("socket_needle", tip, parent=rp_lift, size=0.003)
    # counterweight (knurled), on the tail behind the pivot
    cw_prof = G.fillet([(0.0, 0.0), (0.0072, 0.0), (0.0080, 0.0010), (0.0080, 0.0045), (0.0100, 0.0055), (0.0106, 0.0068), (0.0106, 0.0222), (0.0094, 0.0236), (0.0, 0.0236)], [0, 0.0005, 0.0005, 0.0004, 0.0006, 0.0006, 0.0006, 0.0006, 0], 4)
    cwt = G.lathe("tonearm_counterweight", cw_prof, seg=48, parent=rp_lift,
                  radial_fn=lambda th, r, z: r + (0.00035 * abs(math.sin(th * 24)) if 0.009 < z < 0.020 and r > 0.0105 else 0))
    cwt.data.transform(Matrix.Translation((0, 0.0145, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    G.set_mat(cwt, M["chrome"])
    cwr = G.lathe("tonearm_counterweight_band", [(0.0105, 0.0), (0.0108, 0.0), (0.0108, 0.0016), (0.0105, 0.0016), (0.0105, 0.0)], seg=48, parent=rp_lift)
    cwr.data.transform(Matrix.Translation((0, 0.0145 + 0.0072, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    G.set_mat(cwr, M["brass"])

    # arm rest + clip (static)
    rest_pt = P + 0.098 * Vector((math.sin(REST_YAW), -math.cos(REST_YAW)))
    post_top = Z_ARM - 0.0032 - 0.0004
    ptop = post_top - 0.0016
    post = G.lathe("arm_rest_post", G.fillet([(0, ptop), (0.0052, ptop), (0.0046, ptop - 0.004), (0.0042, ZD + 0.007), (0.0060, ZD + 0.0035), (0.0082, ZD + 0.0012), (0.0085, ZD), (0, ZD)],
                                              [0, 0.0008, 0.0012, 0.003, 0.0015, 0.0006, 0, 0], 4), seg=32, parent=root)
    post.location = (rest_pt.x, rest_pt.y, 0)
    G.set_mat(post, M["chrome"])
    rest_grp = G.empty("arm_rest_frame", (rest_pt.x, rest_pt.y, 0), parent=root, rot=(0, 0, REST_YAW))
    for sx in (-1, 1):   # two ivory prongs either side of the tube
        top = Z_ARM + 0.0025   # prongs cradle the lower 5.7 mm of the 6.4 mm tube; the lifted arm clears them
        pr = G.rbox(f"arm_rest_prong_{'L' if sx < 0 else 'R'}", 0.0022, 0.0062, top - ptop + 0.001, bevel=0.0009, segs=3, parent=rest_grp,
                    loc=(sx * 0.0048, 0, (top + ptop - 0.001) / 2))
        G.set_mat(pr, M["chrome"])
    pad = G.rbox("arm_rest_pad", 0.0074, 0.0062, 0.0016, bevel=0.0006, segs=2, parent=rest_grp, loc=(0, 0, Z_ARM - 0.0032 - 0.0008))
    G.set_mat(pad, M["black"])

    # cue lever
    cb = G.rbox("cue_base", 0.0075, 0.012, 0.0085, bevel=0.0015, parent=root, loc=(CUE.x, CUE.y + 0.003, ZD + 0.00425))
    G.set_mat(cb, M["ivory"])
    rp_cue = G.empty("rp_cue_lever", (CUE.x, CUE.y, ZD + 0.0068), parent=root)
    rod = G.sweep("cue_lever_rod", [Vector((0, 0.002, 0)), Vector((0, -0.010, 0.0005)), Vector((0, -0.019, 0.0015))], G.circle2d(0.0011, 10), parent=rp_cue)
    G.set_mat(rod, M["chrome"])
    tipk = G.lathe("cue_lever_knob", G.fillet([(0, 0.0072), (0.0031, 0.0065), (0.0034, 0.001), (0.0026, 0), (0, 0)], [0, 0.002, 0.0015, 0, 0], 4), seg=24, parent=rp_cue)
    tipk.data.transform(Matrix.Translation((0, -0.019, 0.0015)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    G.set_mat(tipk, M["black"])
    rp_cue.rotation_euler = (0, 0, 0)

    # knobs + pilot lamp
    knob("speed_knob", root, SPEED_KNOB, M).rotation_euler = (0, 0, math.radians(46))  # pointer on "45"
    knob("volume_knob", root, VOLUME_KNOB, M).rotation_euler = (0, 0, math.radians(35))
    bez = G.lathe("pilot_bezel", G.fillet([(0.0040, 0.0026), (0.0062, 0.0024), (0.0067, 0.0), (0.0040, 0.0), (0.0040, 0.0026)], [0, 0.0009, 0, 0, 0], 4), seg=32, parent=root)
    bez.location = (LAMP.x, LAMP.y, ZD)
    G.set_mat(bez, M["chrome"])
    jewel = G.lathe("pilot_jewel", G.fillet([(0, 0.0055), (0.0026, 0.0050), (0.0042, 0.0026), (0.0042, 0.0005), (0, 0.0005)], [0, 0.0014, 0.0008, 0, 0], 4), seg=32, parent=root)
    jewel.location = (LAMP.x, LAMP.y, ZD)
    G.set_mat(jewel, M["lamp"])

    # ---------------- lid (modelled closed, then hinged open)
    HG = 0.0025  # hinge axis sits just behind/above the back top edge so the lid swings clear
    rp_lid = G.empty("rp_lid", (0, CD / 2 + HG, ZT + HG), parent=root)
    lid = G.empty("lid_body", (0, -CD / 2 - HG, -HG), parent=rp_lid)
    GZ = 0.0125  # grille cloth recessed this far behind the lid rim (bezel depth)
    lprof = G.fillet([(LIP, GZ), (LIP, 0.0), (0.0, 0.0), (0.0, LH), (0.014, LH)], [0, 0.0010, 0.0035, 0.006, 0], SEG["fillet"])
    lshell, LUt, LVt = G.loft_rrect("lid_shell", rr, lprof, parent=lid)
    G.orient_outward(lshell, Vector((0, 0, LH * 0.5)))
    lvl = G.arclen(lprof)
    i_rim = min(range(len(lprof)), key=lambda i: (lprof[i][0] + lprof[i][1]) if lprof[i][1] < LH / 2 and i > 1 else 9)
    i_lt = next(i for i, p in enumerate(lprof) if p[1] > LH - 0.0005)
    M["cream"] = tolex_strip("MAT_tolex_cream", LUt, LVt, cream_stops, cream_wear, [lvl[i_rim], lvl[i_lt]], u_corn,
                             [lvl[i_rim] + 0.0060, lvl[i_lt] - 0.0065], thread_cream, 42)
    G.uv_transform(lshell, 1 / LUt, 1 / LVt)
    G.set_mat(lshell, M["cream"])
    ltop = G.rrect_cap("lid_top", rr, 0.014, LH, parent=lid, up=True, uv_fn=lambda x, y: (x / 0.08, y / 0.08))
    G.set_mat(ltop, M["cream_tile"])
    piping("lid_piping_rim", rr, 0.0011, 0.0011, 0.0019, M["red_tile"], lid)
    piping("lid_piping_top", rr, 0.0011, LH - 0.0011, 0.0019, M["red_tile"], lid)
    corner_caps("lid_cap", rr, LH, LH - 0.024, -1, M["brass"], lid, M["brass"])
    gw, gd = CW - 2 * LIP - 0.0016, CD - 2 * LIP - 0.0016
    bulge = lambda x, y: 0.0024 * (1 - (2 * x / gw) ** 2) * (1 - (2 * y / gd) ** 2)  # cloth pillows over the speaker
    nx_, ny_ = 30, 20
    gv, gf, guv = [], [], []
    for j in range(ny_ + 1):
        for i in range(nx_ + 1):
            x, y = -gw / 2 + gw * i / nx_, -gd / 2 + gd * j / ny_
            gv.append((x, y, GZ - bulge(x, y)))
            guv.append((x / gw + 0.5, y / gd + 0.5))
    for j in range(ny_):
        for i in range(nx_):
            a0 = j * (nx_ + 1) + i
            gf.append((a0, a0 + nx_ + 1, a0 + nx_ + 2, a0 + 1))   # faces -z (toward the open lid's front)
    gr = G.mesh_obj("lid_grille", gv, gf, guv, parent=lid, smooth=True)
    G.set_mat(gr, M["grille"])
    tpts, _ = rr.ring(LIP + 0.0016)
    trim = G.sweep("lid_grille_trim", [Vector((p[0], p[1], GZ - 0.0004)) for p in tpts], G.circle2d(0.0013, 6, 1.0, 0.6), parent=lid, cap=False)
    G.set_mat(trim, M["brass"])
    # badge: original script nameplate on the cloth (reads upright when the lid is open)
    fpath = "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf"
    if not os.path.exists(fpath):
        fpath = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
    badge = G.text_mesh("lid_badge", "Water Street", fpath, 0.020, extrude=0.0006, bevel=0.0, parent=lid)
    badge.data.transform(Matrix.Rotation(math.pi, 4, "X"))
    badge.location = (0, -0.050, GZ - bulge(0, -0.050) - 0.0003)
    G.set_mat(badge, M["brass"])
    bar = G.rbox("lid_badge_bar", 0.070, 0.0012, 0.0008, bevel=0.0003, segs=2, parent=lid, loc=(0.004, -0.050 + 0.0095, GZ - bulge(0, -0.0405) - 0.0006))
    G.set_mat(bar, M["brass"])
    # lid latch halves (keepers) on the lid's front wall + hinge leaves
    for i, sx in enumerate((-1, 1)):
        x = sx * 0.098
        kp = G.rbox(f"lid_latch_keeper_{i}", 0.018, 0.0022, 0.016, bevel=0.0008, parent=lid, loc=(x, -CD / 2 - 0.0011, 0.014))
        G.set_mat(kp, M["brass"])
    lf = G.rbox("hinge_leaf_lid", HL, 0.0010, 0.0105, bevel=0.0003, segs=2, parent=lid, loc=(0, CD / 2 + 0.0005, 0.0035 + HG))
    G.set_mat(lf, M["brass"])
    rp_lid.rotation_euler = (LID_OPEN, 0, 0)
    bpy.context.view_layer.update()

    # folding lid stay (left side): bracket inside the case lip -> knee -> bracket on the lid wall
    to_root = root.matrix_world.inverted()
    xs = -CW / 2 + LIP + 0.0035
    A = Vector((xs, 0.050, ZT - 0.002))
    B = to_root @ (lid.matrix_world @ Vector((xs, CD / 2 - 0.055, 0.0035)))
    B.x = xs
    K = (A + B) / 2 + Vector((0, -0.016, 0.004))
    stay_path = [A + (K - A) * t for t in np.linspace(0, 1, 6)] + [K + (B - K) * t for t in np.linspace(0, 1, 6)[1:]]
    stay = G.sweep("lid_stay", stay_path, G.rrect2d(0.0011, 0.0040, 0.0004, 2), parent=root)
    G.set_mat(stay, M["brass"])
    for k, q in enumerate((A, K, B)):
        rv = G.lathe(f"lid_stay_rivet_{k}", G.fillet([(0, 0.0016), (0.0018, 0.0016), (0.0020, 0), (0, 0)], [0, 0.0006, 0, 0], 3), seg=12, parent=root)
        rv.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -0.0008)))
        rv.location = q
        G.set_mat(rv, M["brass"])
    br1 = G.rbox("lid_stay_bracket_case", 0.0012, 0.012, 0.008, bevel=0.0004, segs=2, parent=root, loc=(-CW / 2 + LIP + 0.0006, A.y, A.z - 0.002))
    G.set_mat(br1, M["brass"])

    # a shop sticker on the case front (story: bought second-hand on Water Street)
    sw_, sh_ = 0.036, 0.021
    sverts = [(x, 0, z) for x, z in G.rrect2d(sw_, sh_, 0.0025, 3)]
    sverts = [(x, (-0.0012 if (x > sw_ / 2 - 0.006 and z > sh_ / 2 - 0.006) else 0.0), z) for x, y, z in sverts]  # a lifted corner
    stk = G.mesh_obj("case_sticker", [(0, 0, 0)] + sverts, [(0, i + 1, (i + 1) % len(sverts) + 1) for i in range(len(sverts))],
                     uvs=[(0.5, 0.5)] + [((x / sw_) + 0.5, (z / sh_) + 0.5) for x, _, z in sverts], parent=root, smooth=False)
    stk.location = (-0.112, -CD / 2 - 0.00035, 0.026)
    stk.rotation_euler = (0, math.radians(-4), 0)
    G.recalc(stk)
    if sum(p.normal.y for p in stk.data.polygons) > 0:
        G.flip(stk)
    stex = T.load_png(os.path.join(art_dir, "sticker.png"))
    G.set_mat(stk, T.pbr("MAT_paper_sticker", base=T.to_linear(stex[..., :3]), rough=0.75))

    # soft contact shadow under the case (stops at the sill's front edge)
    Nn = T.res(128)
    uu, vv = T.grid(Nn, Nn)
    ex, ey = CW / 2 + 0.03, CD / 2 + 0.03
    y0s = max(SILL_FRONT_LOCAL_Y, -ey)
    xx = (uu - 0.5) * 2 * ex
    yy = y0s + vv * (ey - y0s)
    dx = np.maximum(np.abs(xx) - (CW / 2 - RC), 0)
    dy = np.maximum(np.abs(yy) - (CD / 2 - RC), 0)
    sd = np.sqrt(dx * dx + dy * dy) - RC
    al = np.clip(0.88 * np.exp(-np.maximum(sd, 0) / 0.006) - 0.02, 0, 0.88) * np.where(sd < 0, 1.0, 1.0)
    shm = T.pbr("SHADOW_contact", base=np.zeros((Nn, Nn, 3), np.float32), alpha=al.astype(np.float32), rough=1.0, alpha_blend=True, spec=0.0)
    cs = G.mesh_obj("rp_contact_shadow", [(-ex, y0s, 0.0004), (ex, y0s, 0.0004), (ex, ey, 0.0004), (-ex, ey, 0.0004)], [(0, 1, 2, 3)],
                    uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], parent=root, smooth=False)
    G.set_mat(cs, shm)

    # ---------------- collision proxy + sockets
    col = G.rbox("col_record_player", CW + 0.004, CD + 0.004, 0.120, bevel=0.0, parent=root, loc=(0, 0, 0.060))
    col.display_type = "BOUNDS"
    G.empty("socket_record_center", (C.x, C.y, ZD + Z_MAT + Z_LABEL), parent=root, size=0.005)
    nr = needle_at(REST_YAW)
    G.empty("socket_tonearm_rest", (nr.x, nr.y, Z_TIP), parent=root, size=0.004)
    nl = needle_at(YAW_LEAD)
    G.empty("socket_tonearm_lead_in", (nl.x, nl.y, Z_TIP), parent=root, size=0.004)
    no = needle_at(YAW_RUNOUT)
    G.empty("socket_tonearm_run_out", (no.x, no.y, Z_TIP), parent=root, size=0.004)
    sw = G.W(*STAGE_WORLD) - G.W(*WORLD)
    stage = G.empty("socket_rat_stage", (sw.x, sw.y, 0.0), parent=root, size=0.02)
    stage.rotation_euler = (0, 0, math.radians(-60))   # rat faces +Z turned toward the player (+X)
    stage["yaw"] = math.radians(-60)

    meta = {
        "rpm": RPM, "platter_dir": -1,
        "yaw": {"rest": REST_YAW, "lead_in": YAW_LEAD, "run_out": YAW_RUNOUT, "mid": YAW_MID},
        "lift_rad": LIFT, "cue_up_rad": CUE_UP, "cue_down_rad": 0.0, "lid_open_rad": LID_OPEN,
        "arm_length": ARM_L, "headshell_offset_rad": offset_angle,
        "groove_r": {"lead_in": GROOVE_OUT, "run_out": GROOVE_IN}, "record_r": REC_R, "label_r": LABEL_R,
        "pivot_local": [P.x, Z_TURRET, -P.y], "record_center_local": [C.x, ZD + Z_MAT + Z_LABEL, -C.y],
        "case": {"w": CW, "d": CD, "h": ZT, "lid_h": LH},
        "notes": "rotations are glTF local radians: rp_platter.rotation.y = platter_dir*omega*t; rp_tonearm.rotation.y = yaw; "
                 "rp_tonearm_lift.rotation.x = lift (negative lifts the stylus); rp_cue_lever.rotation.x (negative = up).",
    }
    root["rp_meta"] = json.dumps(meta)
    return root, meta


KEEP = {"record", "record_label", "pilot_jewel", "col_record_player"}
AO_BAKE = {"deck_plate": 0.012, "case_shell": 0.02, "lid_shell": 0.02,     # object -> AO distance (m)
           "plinth_top": 0.014, "plinth_shell": 0.02}
AO_SAMPLES = 48


def bake_ao(root):
    """Cycles AO into the ORM occlusion (R) channel of uniquely-UV'd materials: contact darkening
    under knobs, turret, rest, latches, handle, corner caps. Moving parts and helpers don't occlude."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = AO_SAMPLES
    if sc.world is None:
        sc.world = bpy.data.worlds.new("bake_world")
    hidden = []
    for o in bpy.data.objects:
        anc, p = False, o
        while p is not None:
            if p.name in ("rp_tonearm", "rp_cue_lever") or p.name.startswith(("col_", "rp_contact_shadow")):
                anc = True
            p = p.parent
        if anc and not o.hide_render:
            o.hide_render = True
            hidden.append(o)
    for name, dist in AO_BAKE.items():
        ob = bpy.data.objects.get(name)
        if ob is None or not ob.data.materials:
            continue
        m = ob.data.materials[0]
        orm = next((n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and n.image.name.endswith("_orm")), None)
        if orm is None:
            print("AO: no ORM on", name)
            continue
        W_, H_ = orm.size
        sc.world.light_settings.distance = dist
        aoimg = bpy.data.images.new(name + "_ao", W_, H_, float_buffer=True)
        aoimg.colorspace_settings.name = "Non-Color"
        tn = m.node_tree.nodes.new("ShaderNodeTexImage")
        tn.image = aoimg
        m.node_tree.nodes.active = tn
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type="AO", margin=6, use_clear=True)
        ao = np.empty(W_ * H_ * 4, np.float32)
        aoimg.pixels.foreach_get(ao)
        ao = ao.reshape(H_, W_, 4)[..., 0]
        px = np.empty(W_ * H_ * 4, np.float32)
        orm.pixels.foreach_get(px)
        px = px.reshape(H_, W_, 4)
        px[..., 0] = px[..., 0] * np.clip(0.3 + 0.7 * ao, 0.3, 1.0)
        orm.pixels.foreach_set(px.ravel())
        orm.pack()
        m.node_tree.nodes.remove(tn)
        bpy.data.images.remove(aoimg)
        # make sure the occlusion channel is exported (glTF Material Output group, Occlusion input)
        nt = m.node_tree
        if not any(n.type == "GROUP" and n.node_tree and n.node_tree.name == "glTF Material Output" for n in nt.nodes):
            sep = next(n for n in nt.nodes if n.type == "SEPARATE_COLOR")
            gn = nt.nodes.new("ShaderNodeGroup")
            gn.node_tree = T._gltf_settings_group()
            nt.links.new(sep.outputs[0], gn.inputs["Occlusion"])
        print("AO baked", name, W_, H_, "mean", float(ao.mean()))
    for o in hidden:
        o.hide_render = False


def merge_by_material(root):
    """Cut draw calls: re-parent meshes to their nearest empty (keeping world transforms) and join
    meshes that share an empty parent and a material. Animated sub-assemblies stay separate."""
    def anc_empty(o):
        p = o.parent
        while p is not None and p.type != "EMPTY":
            p = p.parent
        return p
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in meshes:
        a = anc_empty(o)
        if o.parent is not a:
            mw = o.matrix_world.copy()
            o.parent = a
            o.matrix_world = mw
    groups = {}
    for o in meshes:
        if o.name in KEEP or not o.data.materials:
            continue
        groups.setdefault((o.parent.name, o.data.materials[0].name), []).append(o)
    for (pn, mn), objs in groups.items():
        if len(objs) < 2:
            continue
        objs.sort(key=lambda o: o.name)
        base = objs[0].name
        G.join(objs, f"{pn}__{mn[4:] if mn.startswith('MAT_') else mn}")


if __name__ == "__main__":
    if STYLE == "mcm":
        import music_lib_mcm
        root, meta = music_lib_mcm.build_mcm(sys.modules[__name__])
    else:
        root, meta = build()
        meta["style"] = "suitcase"
        root["rp_meta"] = json.dumps(meta)
    if "--no-ao" not in argv:
        bake_ao(root)
    merge_by_material(root)
    G.export_glb(root, os.path.join(REPO, OUT) if not os.path.isabs(OUT) else OUT)
    print("RP_META", json.dumps(meta))
