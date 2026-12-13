"""Brooklyn Bridge generator (skyline track, bridges unit). Facts: docs/facts/skyline_bridges.json.

    blender -b -P tools/blender/gen_bridge_brooklyn.py -- [--out assets/build/bridges.glb] [--only] [--bearing 315] [--water-y -14.6]

Granite towers with twin pointed arches (battered base, arch surrounds, buttress strips, cornice), four main cables, the
diagonal stays fanning from the tower tops, vertical suspenders, four stiffening trusses (the inner pair carries the
elevated central promenade), two roadways, the anchorages and the start of the masonry approaches; necklace, tower
floodlight, promenade-lamp and aviation lights; car traffic. Without --only the Manhattan Bridge is built as well.
"""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skyline_lib as SL
import gen_bridge_common as C
from gen_bridge_common import *

P = dict(
    tower_b=(40.704102, -73.994359), tower_m=(40.707267, -73.998339),   # OSM ways 317352708, 1255363983
    side=283.5,                                   # 930 ft side spans
    top=84.3, road_tower=36.35, road_mid=43.5,    # 276.6 ft towers; roadway 119.25 ft above water at the towers
    arch_w=10.29, arch_crown=35.66, arch_spring=19.5,   # 33.75 ft arches, crowns 117 ft above the roadway
    plan_hw=(43.0, 17.98), plan_road=(39.9, 14.6), plan_cornice=(38.4, 13.1),   # 141x59, 131x48, 126x43 ft
    o_cab=(5.0, 12.9), deck_hw=12.95,             # 85 ft deck; inner cables ~33 ft apart
    saddle=83.2, sag=33.0, sag_side=7.5,
    prom_h=5.5, prom_hw=2.6,                      # promenade 18 ft above the roadways
    truss_d=5.2, hanger=3.05, stay_n=25, stay_step=4.6, necklace_n=166,
    anch_base=(39.3, 36.3), anch_top=(35.7, 31.7),
)

def build(rng, **kw):
    P.update(facts_params("bb"))     # dimensions come from the facts file; the dict above is only the fallback
    P.update(kw)
    SL.R = rng
    ax = Axis(project(*P["tower_b"]), project(*P["tower_m"]))
    L = ax.L
    BR = SL.bridge
    S0, S1 = -P["side"], L + P["side"]

    def yroad(s):
        if 0 <= s <= L:
            t = s / L
            return WY + P["road_tower"] + (P["road_mid"] - P["road_tower"]) * (1 - (2 * t - 1) ** 2)
        d = -s if s < 0 else s - L
        return WY + P["road_tower"] - 0.0325 * d * (0.85 if d < P["side"] + 40 else 1.0)    # 3.25 % grade
    yprom = lambda s: yroad(s) + P["prom_h"]
    hw0 = P["deck_hw"]

    # ------------------------------------------------ towers
    for st in (0.0, L):
        bid = nid()
        yr = yroad(st)
        Ist = I(bid, T_BB_STONE, yr, WY + P["top"], yr)
        (w0, d0), (w1, d1), (w2, d2) = P["plan_hw"], P["plan_road"], P["plan_cornice"]
        c = ax.xz(st, 0)
        # battered base from the water to the roadway (caisson top + limestone/granite shaft)
        prism(BR, xf(rect(d0 + 2.0, w0 + 2.0), *c, ax.rot), WY - 1.0, WY + 1.2, Ist)
        yo = yr - P["truss_d"] - 1.0          # the openings reach below the roadway so the stiffening trusses pass through
        prism(BR, xf(rect(d0, w0), *c, ax.rot), WY + 1.2, yo + 0.1, Ist, top=xf(rect(d1, w1), *c, ax.rot))
        # shaft above the roadway with the two pointed arches (extruded through the tower)
        aw = P["arch_w"]
        ai = w1 / 2 - 5.3                                    # outer edge of each arch (outer piers ~5.3 m)
        a0, a1 = ai - aw, ai
        ycorn = WY + P["top"] - 4.2
        outer = [(-w1 / 2, yo), (w1 / 2, yo), (w2 / 2, ycorn), (-w2 / 2, ycorn)]
        sf = (yr + P["arch_spring"] - yo) / (yr + P["arch_crown"] - yo)
        holes = [pointed_arch(-a1, -a0, yo - 0.01, yr + P["arch_crown"], spring_frac=sf, n=12),
                 pointed_arch(a0, a1, yo - 0.01, yr + P["arch_crown"], spring_frac=sf, n=12)]
        # _INFO2.z: 0.2 = river faces (floodlit), 0.6 = outer sides, 0.95 = arch reveals (dark)
        cls = lambda n, v, w1=w1: 0.2 if abs(n.z) > 0.7 else (0.95 if abs(v.x) < w1 / 2 - 1.0 and v.y > yr else 0.6)
        axis_outline(BR, ax, outer, holes, st, (d1 + d2) / 2, Ist, seed_fn=cls)
        # arch surrounds: a raised frame around each opening on both faces
        for sgn in (-1, 1):
            o0, o1 = sorted((sgn * a0, sgn * a1))
            fr_out = pointed_arch(o0 - 1.0, o1 + 1.0, yo, yr + P["arch_crown"] + 1.0, spring_frac=(yr + P["arch_spring"] - yo) / (yr + P["arch_crown"] + 1.0 - yo), n=12)
            fr_in = pointed_arch(o0, o1, yo, yr + P["arch_crown"], spring_frac=sf, n=12)
            for face in (-1, 1):
                axis_outline(BR, ax, fr_out, [fr_in], st + face * ((d1 + d2) / 4 + 0.25), 0.5, Ist)
        # buttress strips flanking the arches on the faces, from the base to under the cornice
        for o in (-w1 / 2 + 1.2, -a0 + 0.2, a0 - 0.2, w1 / 2 - 1.2):
            for face in (-1, 1):
                sf = st + face * ((d1 + d2) / 4 + 0.3)
                box_local(BR, ax, sf - 0.3, sf + 0.3, o - 0.9, o + 0.9, WY + 1.2, ycorn - 1.2, Ist)
        # projecting string courses: at the roadway (the old tower 'belt') and at the arch springing
        for yb_, hgt in ((yr - 1.2, 1.1), (yr + P["arch_spring"] - 0.6, 0.7)):
            dw = w1 + (w2 - w1) * max(0.0, (yb_ - yr) / (ycorn - yr)); dd = d1 + (d2 - d1) * max(0.0, (yb_ - yr) / (ycorn - yr))
            for (q0, q1) in ((-dw / 2 - 0.45, -a1), (-a0, a0), (a1, dw / 2 + 0.45)):   # piers only, never across the arches
                box_local(BR, ax, st - dd / 2 - 0.45, st + dd / 2 + 0.45, q0, q1, yb_, yb_ + hgt, Ist)
        # lateral faces: two tall recessed panels per side between the string course and the cornice (shadow lines read at 400 m)
        for sgn in (-1, 1):
            for c in (-0.25, 0.25):
                sc_ = st + c * d1
                q = sgn * (w1 / 2 - 0.05)
                box_local(BR, ax, sc_ - 2.2, sc_ + 2.2, min(q, q - sgn * 0.6), max(q, q - sgn * 0.6), yr + 1.0, ycorn - 3.0, I(bid, T_BB_STONE, yr, WY + P["top"], yr, seed=0.7))
        # cornice (projecting, stepped) and the top block with the saddle houses
        box_local(BR, ax, st - d2 / 2 - 0.9, st + d2 / 2 + 0.9, -w2 / 2 - 0.9, w2 / 2 + 0.9, ycorn, ycorn + 1.4, Ist)
        box_local(BR, ax, st - d2 / 2 - 0.3, st + d2 / 2 + 0.3, -w2 / 2 - 0.3, w2 / 2 + 0.3, ycorn + 1.4, ycorn + 2.4, Ist)
        box_local(BR, ax, st - d2 / 2 + 0.4, st + d2 / 2 - 0.4, -w2 / 2 + 0.4, w2 / 2 - 0.4, ycorn + 2.4, WY + P["top"], Ist)
        # aviation lights on the tower top corners
        for o in (-w2 / 2 + 0.6, w2 / 2 - 0.6):
            lamp(ax.pt(st, o, WY + P["top"] + 0.5), SL.AVI_RED, 16.0, 0.28, mode=1, period=2.0)
        # the 2024 LED tower/arch floodlights (56 fixtures): visible fittings at roadway level and on the cornice
        for face in (-1, 1):
            sf = st + face * (d1 / 2 + 1.0)
            for o in (-w1 / 2 + 2, -a0 - 2, -a1 + 2, a1 - 2, a0 + 2, w1 / 2 - 2):
                lamp(ax.pt(sf, o, yr + 0.6), kelvin(3000), 10.0, 0.3)

    # ------------------------------------------------ cables (lines; necklace-lit), suspenders, stays
    ysad = WY + P["saddle"]
    main = parabola_cable(0, ysad, L, ysad, P["sag"])
    yanch = yroad(S0) - 2.0
    sideb = parabola_cable(S0, yanch, 0, ysad, P["sag_side"])
    sidem = parabola_cable(L, ysad, S1, yroad(S1) - 2.0, P["sag_side"])
    ycab = lambda s: sideb(s) if s < 0 else (sidem(s) if s > L else main(s))
    def deck_top(s, o):
        return yprom(s) - 0.4 if abs(o) < 7 else yroad(s) + 0.3
    for o in (-P["o_cab"][1], -P["o_cab"][0], P["o_cab"][0], P["o_cab"][1]):
        pts = [ax.pt(s, o, ycab(s)) for s in frange(S0, S1, 5.0)]
        rope(pts, 0.42, LK_BB_ROPE, lambda p: 0.55)       # main cables: dark tan, lit by their own necklace
        # vertical suspenders, skipping the stay zones near the towers is NOT done: both coexist on the real bridge
        for s in frange(S0 + 3, S1 - 3, P["hanger"]):
            if abs(s) < 8 or abs(s - L) < 8: continue
            yc = ycab(s); yd = deck_top(s, o)
            if yc - yd > 0.6:
                rope([ax.pt(s, o, yc), ax.pt(s, o, yd)], 0.04, LK_BB_ROPE, lambda p, s=s: math.exp(-max(p[1] - yprom(s) - 3.0, 0.0) / 8.0))
        # diagonal stays from the tower tops
        for st in (0.0, L):
            for sgn in (-1, 1):
                for k in range(P["stay_n"]):
                    se = st + sgn * (9.0 + k * P["stay_step"])
                    if not (S0 < se < S1): continue
                    rope([ax.pt(st + sgn * 4.0, o, ysad - 2.5 - 0.12 * k), ax.pt(se, o, deck_top(se, o))], 0.055, LK_BB_ROPE, lambda p, se=se: math.exp(-max(p[1] - yprom(se) - 3.0, 0.0) / 10.0))
    # necklace: 166 LED lamps on the two outer cables, ~13 m apart (strung along the cable crest)
    n_side = int(P["necklace_n"]) // 2
    for o in (-P["o_cab"][1], P["o_cab"][1]):
        for k in range(n_side):
            s = S0 + 6 + (S1 - S0 - 12) * k / (n_side - 1)
            lamp(ax.pt(s, o, ycab(s) + 0.32), kelvin(3000), 6.5 * rng.uniform(0.8, 1.15), 0.22)

    # ------------------------------------------------ trusses, floor, roadways, promenade
    s_list = frange(S0, S1, 6.1)
    Ist = I(nid(), T_BB_STEEL, WY, WY + 50)
    for o in (-P["o_cab"][1], P["o_cab"][1]):      # outer trusses below the roadway
        truss_members(BR, ax, s_list, lambda s: yroad(s) - P["truss_d"], lambda s: yroad(s) - 0.4, o, lambda s: G(Ist, yroad(s)), wv=0.3, wd=0.25, depth=0.45, xbrace=False)
    for o in (-P["o_cab"][0], P["o_cab"][0]):      # inner trusses rise to the promenade
        truss_members(BR, ax, s_list, lambda s: yroad(s) - P["truss_d"] + 1.0, lambda s: yprom(s) - 0.4, o, lambda s: G(Ist, yroad(s)), wv=0.3, wd=0.25, depth=0.45, xbrace=True)
    for o in (-P["o_cab"][1], -P["o_cab"][0], P["o_cab"][0], P["o_cab"][1]):    # chords
        top = (lambda s: yroad(s) - 0.4) if abs(o) > 8 else (lambda s: yprom(s) - 0.4)
        bot = (lambda s: yroad(s) - P["truss_d"]) if abs(o) > 8 else (lambda s: yroad(s) - P["truss_d"] + 1.0)
        for i in range(len(s_list) - 1):
            sa, sb = s_list[i], s_list[i + 1]
            beam(BR, ax.pt(sa, o, top(sa)), ax.pt(sb, o, top(sb)), 0.55, 0.5, G(Ist, yroad(sa)))
            beam(BR, ax.pt(sa, o, bot(sa)), ax.pt(sb, o, bot(sb)), 0.55, 0.5, G(Ist, yroad(sa)))
    Idk = I(nid(), T_BB_DECK, WY, WY + 50)
    Ipr = I(nid(), T_BB_PROM, WY, WY + 50)
    Iud = I(nid(), T_MB_UNDER, WY, WY + 50)
    Idk0, Ipr0, Iud0, Ist0 = Idk, Ipr, Iud, Ist
    for i in range(len(s_list) - 1):
        sa, sb = s_list[i], s_list[i + 1]
        Idk, Ipr, Iud, Ist = G(Idk0, yroad(sa)), G(Ipr0, yprom(sa)), G(Iud0, yroad(sa) - 6.0), G(Ist0, yroad(sa) - 5.0)
        for sgn in (-1, 1):
            o0, o1 = sorted((sgn * 5.5, sgn * hw0))
            box_local(BR, ax, sa, sb, o0, o1, -0.5, 0.0, Idk, ytop=(yroad(sa), yroad(sb)))
            # outer bottom chord + fascia under the roadway edge
            q0, q1 = sorted((sgn * hw0, sgn * (hw0 - 0.5)))
            box_local(BR, ax, sa, sb, q0, q1, -P["truss_d"] - 0.3, -P["truss_d"] + 0.4, Ist, ytop=(yroad(sa), yroad(sb)))
        # centre: floor under the promenade, promenade planks, its rails
        box_local(BR, ax, sa, sb, -5.5, 5.5, -1.0, -0.4, Iud, ytop=(yroad(sa), yroad(sb)))
        box_local(BR, ax, sa, sb, -P["prom_hw"], P["prom_hw"], -0.35, 0.0, Ipr, ytop=(yprom(sa), yprom(sb)))
    Idk, Ipr, Iud, Ist = Idk0, Ipr0, Iud0, Ist0
    for sgn in (-1, 1):
        for (o, y, w) in ((sgn * P["prom_hw"], 1.1, 0.05), (sgn * hw0, 1.0, 0.06)):
            yf = yprom if abs(o) < 4 else yroad
            rope([ax.pt(s, o, yf(s) + y) for s in s_list[::2]], w, LK_BB_ROPE, lambda p: 0.7)

    # ------------------------------------------------ anchorages and the start of the masonry approaches
    for (sa_, sgn) in ((S0, -1), (S1, 1)):
        bid = nid()
        g = GEO["street_y"] if sgn < 0 else GEO["mn_ground_y"]
        (bl, bw), (tl, tw) = P["anch_base"], P["anch_top"]
        sc = sa_ + sgn * bl / 2
        ytop_ = yroad(sa_) - 1.2
        Ia = I(bid, T_BB_STONE, g, ytop_, ytop_)
        prism(BR, xf(rect(bl, bw), *ax.xz(sc, 0), ax.rot), g, ytop_ - 2.0, Ia, top=xf(rect(tl, tw), *ax.xz(sc, 0), ax.rot))
        prism(BR, xf(rect(tl + 1.6, tw + 1.6), *ax.xz(sc, 0), ax.rot), ytop_ - 2.0, ytop_, Ia)
        # roadway over the anchorage and onto the approach arcade
        s_end = sa_ + sgn * (bl + 260.0)
        ss = frange(sa_, s_end, 6.0)
        for i in range(len(ss) - 1):
            a, b = ss[i], ss[i + 1]
            box_local(BR, ax, min(a, b), max(a, b), -hw0, hw0, -0.5, 0.0, Idk, ytop=(yroad(min(a, b)), yroad(max(a, b))))
        # arcade: masonry walls with segmental arches beyond the anchorage
        s_a0 = sa_ + sgn * bl
        lo, hi = sorted((s_a0, s_end))
        outer = [(lo, g), (hi, g), (hi, yroad(hi) - 0.5), (lo, yroad(lo) - 0.5)]
        holes = []
        for k in range(int((hi - lo) / 28)):
            m = lo + 14 + k * 28
            yy = yroad(m) - 0.5
            if yy - g > 9: holes.append(seg_arch(m - 9, m + 9, g, min(g + 9, yy - 5), min(4.0, yy - g - 9)))
        side_outline(BR, ax, outer, holes, 0.0, 2 * hw0, I(bid, T_BB_STONE, g, ytop_, ytop_ - 30))
        for s in frange(lo + 10, hi - 10, 24.0):
            for o in (-hw0 + 0.8, hw0 - 0.8):
                lamp(ax.pt(s, o, yroad(s) + 6.5), kelvin(3000), 18.0, 0.4)

    # ------------------------------------------------ promenade lamps, roadway lamps
    for s in frange(S0, S1, 24.4):
        for sgn in (-1, 1):
            p0 = ax.pt(s, sgn * (P["prom_hw"] - 0.2), yprom(s))
            SL.lines.strip([p0, ax.pt(s, sgn * (P["prom_hw"] - 0.2), yprom(s) + 3.6)], (0.12, LK_DARK, 0.0))
            lamp(ax.pt(s, sgn * (P["prom_hw"] - 0.2), yprom(s) + 3.7), kelvin(2700), 12.0, 0.35)
            lamp(ax.pt(s + 12.2, sgn * (hw0 - 0.6), yroad(s + 12.2) + 6.0), kelvin(3000), 12.0, 0.3)

    # ------------------------------------------------ traffic: north roadway Manhattan-bound (2 lanes + bike lane),
    # south roadway Brooklyn-bound (3 lanes)
    sA, sB = S0 - P["anch_base"][0] - 240, S1 + P["anch_base"][0] + 240
    def path(o, a, b):
        return [ax.pt(s, o, yroad(s) + 0.7) for s in frange(a, b, 24.0)]
    for o in (10.9, 8.0):
        lane(path(o, sA, sB), 11.0, 75.0, True, rng)
    for o in (-11.6, -9.2, -6.8):
        lane(path(o, sB, sA), 11.0, 60.0, False, rng)
    return ax

if __name__ == "__main__":
    C.build_both_and_export(only="brooklyn" if "--only" in C.argv else None)
