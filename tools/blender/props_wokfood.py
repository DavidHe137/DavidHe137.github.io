"""Wok contents (SPEC §18/§23/§23a): states scramble / saucy / final as one stylised, appetising mound.
Called from props_cook.build_wok; shape and material helpers are in props_cook (import lazily)."""
import math
import random
import numpy as np
import bpy
from mathutils import Vector, Matrix
import props_lib as L
import props_tex as T
from props_dress import simple


def build_contents(cont, oil, t, depth, R, fb):
    from props_cook import (sauce_mat, egg_curd_mat, cooked_tomato_mat, curd_meta, tomato_meta, scallion_ring_thin)
    sauce_m = sauce_mat()
    zw2 = lambda r_: t + depth * (max(0.0, r_ - fb) / (R - fb)) ** 1.7

    def drape(o, cx, cy, lift=0.0):
        """Conform a baked piece to the wok's curved floor: each vertex rides the floor height under it
        (relative to the piece centre), so nothing pokes through the steel or floats off the wall."""
        for v_ in o.data.vertices:
            v_.co.z += zw2(math.hypot(v_.co.x, v_.co.y)) + lift

    # Portion as one centred mound (critic r4): pieces layer up a dome hm(r); in the saucy/final states a glossy
    # sauce dome (glaze) rises through the pile so the egg reads coated and partly buried, not sitting on a disc.
    STATES = {  # n_tom, n_egg, greens, mound height H, mound radius Rm, glaze height (fraction of H), egg scale
        "scramble": (0, 12, 0, 0.012, 0.062, 0.0, 1.22),
        "saucy": (15, 0, 0, 0.012, 0.066, 0.45, 1.0),
        "final": (13, 12, 24, 0.02, 0.068, 0.62, 1.15),
    }
    for st_name, (n_tom, n_egg, greens, H, Rm, glaze, es) in STATES.items():
        g = L.state_group(cont, st_name)
        f2, _ = L.lathe(f"wok_oil_{st_name}", [(0.0, t + 0.0004), (fb + 0.016, t + depth * (0.016 / (R - fb)) ** 1.7 + 0.0005)], seg=48, parent=g)
        L.set_mat(f2, oil)
        rnd = random.Random(sum(map(ord, st_name)))
        hm = lambda r_, H=H, Rm=Rm: H * max(0.0, 1 - (r_ / Rm) ** 2) ** 0.8
        if glaze:
            ph = [rnd.random() * 6 for _ in range(3)]
            Rg = Rm * (1.02 if st_name == "final" else 1.0)
            edge = lambda th: Rg * (1 + 0.08 * math.sin(3 * th + ph[0]) + 0.04 * math.sin(5 * th + ph[1]) + 0.02 * math.sin(11 * th + ph[2]))
            Hg = H * glaze
            prof = [(1.0, t + 0.0004), (0.99, t + 0.0018), (0.97, t + 0.003), (0.94, t + 0.0038)] + [(rho, t + 0.0042 + Hg * (1 - (rho / 0.94) ** 2) ** 0.8) for rho in (0.85, 0.7, 0.55, 0.4, 0.25, 0.1, 0.0)]
            sp, _ = L.lathe(f"wok_sauce_{st_name}", prof, seg=160, parent=g, radial_fn=lambda th, tt, r, z: (r * (edge(th) - 1.0), 0.0))
            L.set_mat(sp, sauce_m)
            beads = []  # a few orange chilli-oil beads on the glaze near its edge
            for k in range(5):
                a = rnd.random() * 6.28
                rho = rnd.uniform(0.72, 0.88)
                bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=1.0)
                bd = bpy.context.active_object
                rb = rnd.uniform(0.0015, 0.0032)
                bd.scale = (rb, rb * rnd.uniform(0.8, 1.0), 0.0005)
                bd.location = (rho * edge(a) * math.cos(a), rho * edge(a) * math.sin(a), t + 0.0042 + Hg * (1 - (rho / 0.94) ** 2) ** 0.8 + 0.0001)
                L.bake_transform(bd)
                bd.data.shade_smooth()
                beads.append(bd)
            bj = L.join(beads, f"wok_oil_beads_{st_name}")
            bj.parent = g
            L.set_mat(bj, simple("FOOD_chilli_oil_bead", "#f2a03a", 0.04, coat=1.0, coat_rough=0.02))
        parts_t, parts_e, parts_g, parts_w = [], [], [], []

        def place(o, r, a, lift):
            o.location = (r * math.cos(a), r * math.sin(a), 0)
            L.bake_transform(o)
            drape(o, r * math.cos(a), r * math.sin(a), lift=lift)

        for k in range(n_egg):
            a = rnd.random() * 6.28
            r = Rm * 0.92 * math.sqrt(rnd.random())
            e = curd_meta(rnd)
            e.scale = (es, es, es)
            e.rotation_euler = (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), a)
            place(e, r, a, hm(r) * (rnd.uniform(0.35, 1.0) if st_name == "scramble" else rnd.uniform(0.2, 0.8)) + (0.0003 if st_name == "scramble" else 0.0))
            parts_e.append(e)
        for k in range(n_tom):
            a = rnd.random() * 6.28
            r = Rm * 0.9 * math.sqrt(rnd.random())
            w = tomato_meta(rnd)
            sc = rnd.uniform(0.85, 1.2)
            w.scale = (sc, sc * rnd.uniform(0.85, 1.1), sc * rnd.uniform(0.7, 1.0))
            w.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), a + rnd.uniform(-1, 1))
            place(w, r, a, hm(r) * rnd.uniform(0.75, 1.25) + 0.001)
            parts_t.append(w)
        for k in range(greens):
            a = rnd.random() * 6.28
            r = Rm * 0.85 * math.sqrt(rnd.random())
            ringp = scallion_ring_thin(rnd)
            ringp.rotation_euler = (rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), a)
            place(ringp, r, a, hm(r) + 0.0095 + rnd.uniform(-0.002, 0.003))
            (parts_w if k % 5 == 0 else parts_g).append(ringp)
        for parts, nm, mk in ((parts_t, "tomato", lambda: cooked_tomato_mat()),
                              (parts_e, "egg", lambda: egg_curd_mat("FOOD_wok_egg_sauced" if st_name == "final" else "FOOD_wok_egg")),
                              (parts_g, "greens", lambda: simple("FOOD_scallion_green_ring", "#4ea030", 0.4, double_sided=True, extras=dict(sss=list(T.srgb("#6aba3a")), sss_strength=0.6))),
                              (parts_w, "whites", lambda: simple("FOOD_scallion_white_ring", "#e4ecc0", 0.35, double_sided=True, extras=dict(sss=list(T.srgb("#e0f0b0")), sss_strength=0.6)))):
            if not parts:
                continue
            j = L.join(parts, f"wok_{nm}_{st_name}")
            j.parent = g
            j.data.materials.clear()
            L.set_mat(j, mk())

