"""Manhattan Bridge generator (skyline track, bridges unit). Facts: docs/facts/skyline_bridges.json.

    blender -b -P tools/blender/gen_bridge_manhattan.py -- [--out assets/build/bridges.glb] [--only] [--bearing 315] [--water-y -14.6]

Builds, in bridge space (s along the axis from the Brooklyn tower, o lateral, + = north/east side):
  steel towers (two legs of two columns, latticed, with the arched top portal, cornice, caps and finials as massing),
  masonry piers, four main cables (tubes) with suspenders (lines), four stiffening trusses (chords as beams, webs as
  lattice planes cut in the shader), the lower level (centre roadway + four subway tracks), the two upper roadways,
  the south walkway and north bikeway, both anchorages (the Brooklyn one with its archway), the approach viaducts,
  roadway, walkway, necklace and aviation lights, car traffic and subway trains.
Without --only, the Brooklyn Bridge is built as well so bridges.glb is always complete.
"""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skyline_lib as SL
import gen_bridge_common as C
from gen_bridge_common import *

# ---------------------------------------------------------------- parameters (metres; heights above the river surface WY)
P = dict(
    # OSM footprint centroids (ways 317352033, 1255353996 towers; 1255353998, 1017507380 anchorages)
    tower_b=(40.705115, -73.989441), tower_m=(40.708811, -73.991494),
    anch_b_s=(-221.0, -293.0), anch_m_s=(667.0, 739.0),        # anchorage blocks along the axis (river face, back face): 237 ft long
    end_b=-649.0, end_m=1165.0,                                  # ends of the bridge structure (OSM bridge ways)
    tower_top=101.5, finial=106.7, saddle=99.4,                  # 330 ft to the cable tops, 350 ft to the finials
    deck_tower=38.0, deck_mid=42.3, deck_anch=35.8,             # lower-level floor; 135 ft clearance at mid-span
    truss_depth=7.3, panel=6.1,                                  # 24 ft stiffening trusses; suspender spacing
    o_in=6.1, o_out=14.6,                                        # truss/cable planes: inner trusses 40 ft apart, outer 28 ft further out
    walk=(15.4, 18.9),                                           # walkway (south) / bikeway (north), lower level, outside the trusses
    cable_r=0.27, sag_main=44.0, sag_side=9.0,                   # 21 1/4 in cables; ~1/10 sag ratio
    train_stage=(260.0, 40.0, -60.0, 150.0),                     # station of each track's first train head at t = 5 s
    hero_range=140.0, hero_n=24, glow_gain=0.035, glow_size=1.8,     # wet-glint lamp table around the Brooklyn tower; rain halo
    pier_top=7.0, pier=(20.7, 40.8),            # 68 x 134 ft piers, 23 ft above high water
    col_w=1.5, col_d=(9.75, 3.0),                                # 5 ft columns tapering 32 ft -> 10 ft along the axis
    anch_h=41.1, anch_w=55.5, arch=14.0,                         # 237 x 182 x 135 ft anchorages, 46 x 46 ft arch
)

def build(rng, **kw):
    P.update(facts_params("mb"))     # dimensions come from the facts file; the dict above is only the fallback
    P.update(kw)
    SL.R = rng
    A = project(*P["tower_b"]); B = project(*P["tower_m"])
    ax = Axis(A, B)
    L = ax.L
    bid_t = [nid(), nid()]
    BR = SL.bridge
    oi, oo = P["o_in"], P["o_out"]
    sA0, sA1 = P["anch_b_s"]; sM0, sM1 = P["anch_m_s"]

    # ------------------------------------------------ deck profile (lower-level floor height, world y)
    def ylow(s):
        if 0 <= s <= L:
            t = s / L
            return WY + P["deck_tower"] + (P["deck_mid"] - P["deck_tower"]) * (1 - (2 * t - 1) ** 2)
        if -260 <= s < 0:     # Brooklyn side span, then over the anchorage
            return WY + P["deck_tower"] + (P["deck_anch"] - P["deck_tower"]) * (-s / -sA0)
        if L < s <= sM1 + 10:
            return WY + P["deck_tower"] + (P["deck_anch"] - P["deck_tower"]) * ((s - L) / (sM0 - L))
        if s < -260:          # Brooklyn approach: descends toward Flatbush Ave Extension
            f = (-260 - s) / (-260 - P["end_b"])
            y_anch = WY + P["deck_tower"] + (P["deck_anch"] - P["deck_tower"]) * (260 / -sA0)
            y_end = GEO["street_y"] + 9.0
            return y_anch + (y_end - y_anch) * (f ** 1.15)
        f = (s - (sM1 + 10)) / (P["end_m"] - (sM1 + 10))
        y_anch = WY + P["deck_tower"] + (P["deck_anch"] - P["deck_tower"]) * ((sM1 + 10 - L) / (sM0 - L))
        y_end = GEO["mn_ground_y"] + 8.0
        return y_anch + (y_end - y_anch) * (f ** 1.15)
    TD = P["truss_depth"]
    yb = lambda s: ylow(s) - 1.25           # bottom chord centre
    yt = lambda s: yb(s) + TD               # top chord centre
    yup = lambda s: yt(s) + 0.55            # upper roadway surface

    # ------------------------------------------------ towers
    YT, YS = WY + P["tower_top"], WY + P["saddle"]
    for k, st in enumerate((0.0, L)):
        bid = bid_t[k]
        yp = WY + P["pier_top"]
        Ist = I(bid, T_MB_STONE, WY - 1.0, yp)
        # masonry pier with a battered skirt and a chamfered coping
        pw, pd = P['pier']
        prism(BR, xf(chamfer(pw + 1.0, pd + 1.0, 2.0), *ax.xz(st, 0), ax.rot), WY - 1.0, yp - 1.2, Ist, top=xf(chamfer(pw - 0.4, pd - 0.4, 1.6), *ax.xz(st, 0), ax.rot))
        prism(BR, xf(chamfer(pw + 0.4, pd + 0.4, 1.8), *ax.xz(st, 0), ax.rot), yp - 1.2, yp, Ist)
        # four columns (two legs), tapering along the axis 7.2 m -> 3.6 m, 2.3 m wide across
        Ist_ = I(bid, T_MB_STEEL, ylow(st), YT, ylow(st))
        d0, d1 = P['col_d']; cw = P['col_w']
        dep = lambda y: d0 + (d1 - d0) * (y - yp) / (YT - yp)
        for o in (-oo, -oi, oi, oo):
            prism(BR, xf(rect(dep(yp), cw), *ax.xz(st, o), ax.rot), yp, YT - 3.2, Ist_, top=xf(rect(dep(YT - 3.2), cw), *ax.xz(st, o), ax.rot), cap=False)
            # granite pedestal under each column (stepped), then the steel base shoe
            prism(BR, xf(rect(dep(yp) + 3.2, cw + 3.2), *ax.xz(st, o), ax.rot), yp, yp + 2.4, Ist, top=xf(rect(dep(yp) + 2.4, cw + 2.4), *ax.xz(st, o), ax.rot))
            # base shoe
            prism(BR, xf(rect(dep(yp) + 1.4, 3.4), *ax.xz(st, o), ax.rot), yp + 2.4, yp + 3.6, Ist_, top=xf(rect(dep(yp) + 0.4, 2.7), *ax.xz(st, o), ax.rot))
        # leg lattice: X bracing in the leg's mid-plane between its two columns, battens at panel ends
        def lattice(o0, o1, y0, y1, n, w=0.42):
            hs = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
            for i in range(n):
                for face in (-1, 1):
                    sf = st + face * dep(hs[i]) * 0.36
                    sf1 = st + face * dep(hs[i + 1]) * 0.36
                    beam(BR, ax.pt(sf, o0, hs[i]), ax.pt(sf1, o1, hs[i + 1]), w, w, Ist_)
                    beam(BR, ax.pt(sf, o1, hs[i]), ax.pt(sf1, o0, hs[i + 1]), w, w, Ist_)
            for h in hs:
                box_local(BR, ax, st - dep(h) * 0.45, st + dep(h) * 0.45, o0, o1, h - 0.3, h + 0.3, Ist_)
        yd = ylow(st)
        for sgn in (-1, 1):
            o0, o1 = sorted((sgn * (oi + 1.15), sgn * (oo - 1.15)))
            lattice(o0, o1, yp + 1.6, yd - 2.0, 7, w=0.32)          # below the deck
            lattice(o0, o1, yd + TD + 2.8, YS - 12.5, 12, w=0.3)    # above the upper roadway opening
            # deck-level portal of each leg: the upper roadway passes through the leg
            box_local(BR, ax, st - dep(yd) * 0.5, st + dep(yd) * 0.5, o0, o1, yd + TD + 0.9, yd + TD + 2.8, Ist_)
        # transverse struts between the legs: below deck X, deck strut
        for (ya, yb_) in ((yp + 1.6, (yp + yd) / 2 - 1), ((yp + yd) / 2 - 1, yd - 2.0)):
            for face in (-1, 1):
                sf = st + face * dep(ya) * 0.36
                beam(BR, ax.pt(sf, -oi + 1.1, ya), ax.pt(sf, oi - 1.1, yb_), 0.5, 0.5, Ist_)
                beam(BR, ax.pt(sf, oi - 1.1, ya), ax.pt(sf, -oi + 1.1, yb_), 0.5, 0.5, Ist_)
        box_local(BR, ax, st - 2.6, st + 2.6, -oi, oi, yd - 3.2, yd - 1.8, Ist_)
        # top portal: deep cross-girder with an arched soffit between the legs, cornice, leg caps, finials
        Iorn = I(bid, T_MB_ORN, ylow(st), YT, YS)
        hw = oo + 1.15
        yp0 = YS - 12.5          # portal bottom at the legs
        outer = [(-hw, yp0), (hw, yp0), (hw, YT - 3.2), (-hw, YT - 3.2)]
        holes = [round_arch(-oi + 1.15, oi - 1.15, yp0 - 0.01, yp0 + 3.2, n=14)]
        for sgn in (-1, 1):   # the upper part of each leg is panelled: two small arched lights per leg
            for c in (0.3, 0.7):
                oc = sgn * (oi + (oo - oi) * c)
                holes.append(round_arch(oc - 1.2, oc + 1.2, yp0 + 1.8, yp0 + 6.4, n=8))
        axis_outline(BR, ax, outer, holes, st, 3.6, Iorn)
        # cornice band (projecting) and a blocking course
        box_local(BR, ax, st - 2.6, st + 2.6, -hw - 0.6, hw + 0.6, YT - 3.2, YT - 2.2, Iorn)
        box_local(BR, ax, st - 2.2, st + 2.2, -hw - 0.2, hw + 0.2, YT - 2.2, YT - 1.4, Iorn)
        # caps over each leg: stepped housing for the saddles, a dome-like cap and a finial ball
        for sgn in (-1, 1):
            oc = sgn * (oi + oo) / 2
            box_local(BR, ax, st - 2.3, st + 2.3, oc - 6.0, oc + 6.0, YT - 1.4, YT, Iorn)
            prism(BR, xf(rect(4.2, 11.4), *ax.xz(st, oc), ax.rot), YT, YT + 0.6, Iorn, top=xf(rect(3.0, 9.4), *ax.xz(st, oc), ax.rot))
            for o in (sgn * oi, sgn * oo):
                prism(BR, xf(circle(0.95, 12), *ax.xz(st, o), 0), YT + 0.6, YT + 0.9, Iorn)
                yf = WY + P["finial"]
                prism(BR, xf(circle(0.9, 12), *ax.xz(st, o), 0), YT + 0.9, YT + 2.0, Iorn, top=xf(circle(0.55, 12), *ax.xz(st, o), 0))
                prism(BR, xf(circle(0.38, 10), *ax.xz(st, o), 0), YT + 2.0, yf - 2.2, Iorn, cap=False)
                ball(BR, *ax.pt(st, o, yf - 1.15), 1.05, Iorn)
                prism(BR, xf(circle(0.12, 6), *ax.xz(st, o), 0), yf - 0.15, yf + 0.25, Iorn, top=xf(circle(0.03, 6), *ax.xz(st, o), 0))
                # aviation obstruction lights on the finials
                lamp(ax.pt(st, o, WY + P["finial"] + 0.3), SL.AVI_RED, 18.0, 0.3, mode=1, phase=0.13 * k, period=2.0)
        # pilaster panels on the portal face (relief that catches roadway light)
        for o in (-oo, -oi, oi, oo):
            for face in (-1, 1):
                box_local(BR, ax, st + face * 1.8 - 0.15, st + face * 1.8 + 0.15, o - 0.9, o + 0.9, yp0 - 0.6, YT - 3.2, Iorn)

    # ------------------------------------------------ main cables (tubes), suspenders (lines), necklace
    s_cab_b, s_cab_m = sA0 + 1.0, sM0 - 1.0
    y_anch_b, y_anch_m = ylow(s_cab_b) - 4.0, ylow(s_cab_m) - 4.0
    main = parabola_cable(0, YS, L, YS, P["sag_main"])
    side_b = parabola_cable(s_cab_b, y_anch_b, 0, YS, P["sag_side"])
    side_m = parabola_cable(L, YS, s_cab_m, y_anch_m, P["sag_side"])
    def ycab(s):
        if s < 0: return side_b(s)
        if s > L: return side_m(s)
        return main(s)
    Icab = I(nid(), T_MB_CABLE, WY, YS)
    litp = lambda p, s: math.exp(-max(p[1] - (yup(s) + 7.0), 0.0) / 9.0)
    for o in (-oo, -oi, oi, oo):
        for (s0, s1, step) in ((s_cab_b, 0.0, 4.0), (0.0, L, 4.0), (L, s_cab_m, 4.0)):
            ss_ = frange(s0, s1, step)
            for j in range(len(ss_) - 1):     # per-piece deck height so the lamps below light the cable belly
                pts = [ax.pt(s, o, ycab(s) + P["cable_r"]) for s in ss_[j:j + 2]]
                tube(BR, pts, P["cable_r"], G(Icab, yup(min(max(ss_[j], sA0), sM0)) - 6.0), n=8, u0=ss_[j])
        # saddle housings sit inside the caps; cable bands + suspenders at each panel point
        pn = P["panel"]
        for (s0, s1) in ((s_cab_b + pn, -pn * 0.5), (pn * 0.5, L - pn * 0.5), (L + pn * 0.5, s_cab_m - pn)):
            n = int((s1 - s0) / pn)
            for i in range(n + 1):
                s = s0 + (s1 - s0) * i / max(n, 1)
                yc = ycab(s)
                ydk = yt(s) + 0.45
                if yc - ydk > 0.8:
                    for dz in (-0.18, 0.18):    # suspender pairs read as one rope at distance
                        rope([ax.pt(s + dz, o, yc), ax.pt(s + dz, o, ydk)], 0.07, LK_MB_ROPE, lambda p, s=s: litp(p, s))
    # necklace: LED lamps along all four cables (NYC DOT 2010-13 rehabilitation)
    for o in (-oo, -oi, oi, oo):
        for (s0, s1) in ((s_cab_b + 4, -3.0), (3.0, L - 3.0), (L + 3.0, s_cab_m - 4)):
            for s in frange(s0, s1, P["panel"] * 1.5):
                lamp(ax.pt(s, o, ycab(s) + P["cable_r"] * 2 + 0.06), kelvin(rng.uniform(4300, 4800)), 3.6 * rng.uniform(0.8, 1.2), 0.11)

    # ------------------------------------------------ stiffening trusses, floor, decks (anchorage to anchorage)
    s_list = frange(sA0 - 2, sM0 + 2, P["panel"])
    Ich = I(nid(), T_MB_STEEL, WY, WY + 50)
    for o in (-oo, -oi, oi, oo):
        truss_members(BR, ax, s_list, lambda s: yb(s) + 0.4, lambda s: yt(s) - 0.4, o, lambda s: (Ich[0], float(T_MB_TRUSS), ylow(s), -1.0, Ich[4], Ich[5]), wv=0.4, wd=0.26, depth=0.6, xbrace=True)
        for i in range(len(s_list) - 1):
            sa, sb = s_list[i], s_list[i + 1]
            beam(BR, ax.pt(sa, o, yb(sa)), ax.pt(sb, o, yb(sb)), 0.95, 0.9, G(Ich, ylow(sa)))      # bottom chord
            beam(BR, ax.pt(sa, o, yt(sa)), ax.pt(sb, o, yt(sb)), 0.95, 0.9, G(Ich, ylow(sa)))      # top chord
    # floor beams under the lower level at every panel point, the lower deck, upper roadways, walk/bike decks
    Iud = I(nid(), T_MB_UNDER, WY, WY + 50)
    Idk = I(nid(), T_MB_DECK, WY, WY + 50)
    w0, w1 = P["walk"]
    Iud0, Idk0, Ich0 = Iud, Idk, Ich
    for i in range(len(s_list) - 1):
        sa, sb = s_list[i], s_list[i + 1]
        Iud, Idk, Ich = G(Iud0, ylow(sa)), G(Idk0, ylow(sa)), G(Ich0, ylow(sa))
        # floor beam (deep plate girder between the outer trusses, brackets out to the walkways)
        box_local(BR, ax, sa - 0.07, sa + 0.07, -oo, oo, -2.25, -1.18, Iud, ytop=(ylow(sa), ylow(sa)), caps=False)     # I-section web
        box_local(BR, ax, sa - 0.3, sa + 0.3, -oo, oo, -2.33, -2.25, Iud, ytop=(ylow(sa), ylow(sa)))                 # bottom flange
        for sgn in (-1, 1):
            q0, q1 = sorted((sgn * oo, sgn * (w1 - 0.3)))
            beam(BR, ax.pt(sa, sgn * oo, ylow(sa) - 2.2), ax.pt(sa, sgn * (w1 - 0.3), ylow(sa) - 0.9), 0.35, 0.35, Ich)
        # stringers under the tracks and roadway, bottom lateral X bracing between the outer bottom chords
        for o in (-11.7, -7.9, 0.0, 7.9, 11.7):
            box_local(BR, ax, sa, sb, o - 0.06, o + 0.06, -1.7, -1.18, Iud, ytop=(ylow(sa), ylow(sb)), caps=False)
        if i % 2 == 0 and i + 2 < len(s_list):
            sc = s_list[i + 2]
            beam(BR, ax.pt(sa, -oo, yb(sa) - 0.2), ax.pt(sc, oo, yb(sc) - 0.2), 0.3, 0.3, Ich)
            beam(BR, ax.pt(sa, oo, yb(sa) - 0.2), ax.pt(sc, -oo, yb(sc) - 0.2), 0.3, 0.3, Ich)
        box_local(BR, ax, sa, sb, -w1, w1, -1.15, -0.75, Iud, ytop=(ylow(sa), ylow(sb)))
        # lower level: track beds (dark) either side, roadway (wet asphalt) between the inner trusses
        box_local(BR, ax, sa, sb, -oi + 0.5, oi - 0.5, -0.45, 0.0, Idk, ytop=(ylow(sa), ylow(sb)))
        for sgn in (-1, 1):
            o0, o1 = sorted((sgn * (oi + 0.5), sgn * (oo - 0.5)))
            box_local(BR, ax, sa, sb, o0, o1, -0.75, -0.15, Iud, ytop=(ylow(sa), ylow(sb)))
            # upper roadway slab between the inner and outer trusses
            box_local(BR, ax, sa, sb, o0 - 0.1 * sgn, o1 + 0.1 * sgn, -0.45, 0.0, G(Idk, yup(sa)), ytop=(yup(sa), yup(sb)))
            # walkway (south) / bikeway (north): cantilevered deck outside the outer truss
            q0, q1 = sorted((sgn * w0, sgn * w1))
            box_local(BR, ax, sa, sb, q0, q1, -0.35, 0.0, Idk, ytop=(ylow(sa) + 0.2, ylow(sb) + 0.2))
        # top lateral bracing over the centre (between the inner trusses)
        if i % 2 == 0 and i + 2 < len(s_list):
            sc = s_list[i + 2]
            beam(BR, ax.pt(sa, -oi, yt(sa) + 0.2), ax.pt(sc, oi, yt(sc) + 0.2), 0.35, 0.35, Ich)
            beam(BR, ax.pt(sa, oi, yt(sa) + 0.2), ax.pt(sc, -oi, yt(sc) + 0.2), 0.35, 0.35, Ich)
    Iud, Idk, Ich = Iud0, Idk0, Ich0
    # railings and fences (lines): walkway fence, bikeway fence, upper-roadway parapets
    for sgn in (-1, 1):
        for (o, h, w) in ((sgn * w1, 2.4, 0.06), (sgn * w1, 1.1, 0.05), (sgn * (oo + 0.4), 1.2, 0.05)):
            pts = [ax.pt(s, o, ylow(s) + 0.2 + h) for s in s_list[::2]]
            rope(pts, w, LK_MB_ROPE, lambda p: 0.45)
        pts = [ax.pt(s, sgn * (oo - 0.3), yup(s) + 1.05) for s in s_list[::2]]
        rope(pts, 0.06, LK_MB_ROPE, lambda p: 0.8)
        for s in s_list[::2]:     # fence posts
            rope([ax.pt(s, sgn * w1, ylow(s) + 0.2), ax.pt(s, sgn * w1, ylow(s) + 2.6)], 0.06, LK_MB_ROPE, lambda p: 0.45)

    # ------------------------------------------------ anchorages (granite) with the Brooklyn archway
    for (s0, s1, g) in ((sA1, sA0, GEO["street_y"]), (sM0, sM1, GEO["mn_ground_y"])):
        bid = nid()
        Is = I(bid, T_MB_STONE, g, WY + 31.0)
        hw = P['anch_w'] / 2
        ytop_ = min(g + P['anch_h'] - 2.2, ylow(s0) - 4.6)   # the decks run over the top
        if s0 < 0:
            # Brooklyn: the Archway (Anchorage Place) runs under the anchorage across the bridge
            outer = [(s0, g), (s1, g), (s1, ytop_), (s0, ytop_)]
            sm = (s0 + s1) / 2
            a = P['arch']
            holes = [seg_arch(sm - a / 2, sm + a / 2, g, g + a - 4.0, 4.0, n=12)]
            side_outline(BR, ax, outer, holes, 0.0, 2 * hw, Is)
        else:
            prism(BR, ax.quad(s0, s1, -hw, hw), g, ytop_, Is)
        # plinth batter, cornice, parapet
        prism(BR, ax.quad(s0 - 1.2, s1 + 1.2, -hw - 1.2, hw + 1.2), g, g + 3.0, Is, top=ax.quad(s0 - 0.2, s1 + 0.2, -hw - 0.2, hw + 0.2))
        prism(BR, ax.quad(s0 - 0.8, s1 + 0.8, -hw - 0.8, hw + 0.8), ytop_, ytop_ + 1.2, Is)
        prism(BR, ax.quad(s0 - 0.2, s1 + 0.2, -hw - 0.2, hw + 0.2), ytop_ + 1.2, ytop_ + 2.2, Is)
        # pilaster buttresses on the long faces
        for sgn in (-1, 1):
            for s in frange(s0 + 3, s1 - 3, (s1 - s0 - 6) / 4):
                prism(BR, ax.quad(s - 1.3, s + 1.3, sgn * hw - 0.9, sgn * hw + 0.9), g + 3.0, ytop_, Is)
        # deck continues over the anchorage on steel bents (the cables splay into the top face)
        for s in frange(s0, s1, 12.0):
            for o in (-oo, -oi, oi, oo):
                prism(BR, xf(rect(1.2, 1.2), *ax.xz(s, o), ax.rot), ytop_ + 2.2, yb(s) - 0.45, Ich, cap=False)

    # ------------------------------------------------ approach viaducts (steel bents + plate girders, two levels)
    for (s0, s1) in ((P["end_b"], sA1), (sM1, P["end_m"])):
        g = GEO["street_y"] if s0 < 0 else GEO["mn_ground_y"]
        ss = frange(s0, s1, 7.0)
        for i in range(len(ss) - 1):
            sa, sb = ss[i], ss[i + 1]
            ya, yb2 = ylow(sa), ylow(sb)
            # lower level floor + track beds, upper roadway deck carried on a box structure
            box_local(BR, ax, sa, sb, -oi + 0.5, oi - 0.5, -0.45, 0.0, Idk, ytop=(ya, yb2))
            for sgn in (-1, 1):
                o0, o1 = sorted((sgn * (oi + 0.5), sgn * (oo + 0.6)))
                box_local(BR, ax, sa, sb, o0, o1, -0.75, -0.15, Iud, ytop=(ya, yb2))
                box_local(BR, ax, sa, sb, o0, o1, TD - 1.2 - 0.45, TD - 1.2 + 0.1, Idk, ytop=(ya, yb2))
                # plate-girder fascia (solid steel webs) at the outer edge of each level
                box_local(BR, ax, sa, sb, sgn * (oo + 0.6) - 0.15, sgn * (oo + 0.6) + 0.15, -2.4, 1.1, I(Ich[0], T_MB_STEEL, g, WY + 50), ytop=(ya, yb2))
                box_local(BR, ax, sa, sb, sgn * (oo + 0.6) - 0.15, sgn * (oo + 0.6) + 0.15, TD - 3.0, TD - 0.1, I(Ich[0], T_MB_STEEL, g, WY + 50), ytop=(ya, yb2))
                # columns between the levels at the girder lines
            if i % 3 == 0:
                for o in (-oo - 0.6, -oi, oi, oo + 0.6):
                    prism(BR, xf(rect(0.9, 0.9), *ax.xz(sa, o), ax.rot), ya + 0.1, ya + TD - 1.6, Ich, cap=False)
            # steel bents down to the street every ~21 m: two latticed columns per side and a cap girder
            if i % 3 == 0 and ya - g > 4:
                for o in (-oo, -oi, oi, oo):
                    prism(BR, xf(rect(1.3, 1.3), *ax.xz(sa, o), ax.rot), g, ya - 2.4, Ich, top=xf(rect(1.0, 1.0), *ax.xz(sa, o), ax.rot), cap=False)
                    prism(BR, xf(rect(2.2, 2.2), *ax.xz(sa, o), ax.rot), g, g + 1.0, I(nid(), T_MB_STONE, g, g + 1))
                box_local(BR, ax, sa - 0.6, sa + 0.6, -oo - 0.6, oo + 0.6, -3.4, -2.4, Ich, ytop=(ya, ya))
                hmid = (g + ya - 2.4) / 2
                for o0, o1 in ((-oo, -oi), (oi, oo)):
                    beam(BR, ax.pt(sa, o0, g + 2), ax.pt(sa, o1, hmid), 0.35, 0.35, Ich)
                    beam(BR, ax.pt(sa, o1, g + 2), ax.pt(sa, o0, hmid), 0.35, 0.35, Ich)
                    beam(BR, ax.pt(sa, o0, hmid), ax.pt(sa, o1, ya - 2.4), 0.35, 0.35, Ich)
                    beam(BR, ax.pt(sa, o1, hmid), ax.pt(sa, o0, ya - 2.4), 0.35, 0.35, Ich)
        # subway portal at the far end (track bed drops into a dark box)
        se = P["end_b"] if s0 < 0 else P["end_m"]
        sgn_e = -1 if s0 < 0 else 1
        prism(BR, ax.quad(se, se + sgn_e * 12, -oo - 1, oo + 1), g, ylow(se) + TD, I(nid(), T_PORTAL, g, ylow(se) + TD))

    # ------------------------------------------------ lights
    roadway = kelvin(4000)       # NYC DOT LED cobra heads on the upper roadways
    lower = kelvin(2200)         # lower-level / walkway fixtures: warm, sodium-like
    s_lamps = frange(sA0 - 10, sM0 + 10, 30.5)
    hero = []          # lamps near the Brooklyn tower (the hero at 145 m): real positions for the wet GGX glints in the shader
    def hlamp(p, col, inten, size):
        lamp(p, col, inten, size)
        st_, _ = ax.station(p[0], p[2])
        if abs(st_) < P["hero_range"]: hero.append((abs(st_), p, col, inten))
    for s in s_lamps:
        for sgn in (-1, 1):
            # upper roadway lamps on short posts at the outer truss, arm over the lanes
            base = ax.pt(s, sgn * (oo + 0.2), yup(s))
            Ipost = G(Ich, yup(s))
            beam(BR, base, ax.pt(s, sgn * (oo + 0.2), yup(s) + 5.3), 0.2, 0.2, Ipost)
            beam(BR, ax.pt(s, sgn * (oo + 0.2), yup(s) + 5.2), ax.pt(s, sgn * (oo - 1.9), yup(s) + 5.55), 0.12, 0.14, Ipost)
            box_local(BR, ax, s - 0.25, s + 0.25, min(sgn * (oo - 2.2), sgn * (oo - 1.3)), max(sgn * (oo - 2.2), sgn * (oo - 1.3)), 5.4, 5.62, Ipost, ytop=(yup(s), yup(s)))
            hlamp(ax.pt(s, sgn * (oo - 1.75), yup(s) + 5.3), roadway, 13.0 * rng.uniform(0.85, 1.1), 0.16)
            # walkway / bikeway lamps on the fence posts
            hlamp(ax.pt(s + 15.0, sgn * (w1 - 0.3), ylow(s + 15.0) + 3.4), kelvin(rng.choice((2200, 2700, 3500))), 10.0 * rng.uniform(0.7, 1.15), 0.18)
            # lower-level fixtures under the upper deck (track and roadway lighting seen through the truss)
            hlamp(ax.pt(s + 7.0, sgn * (oi + 1.5), ylow(s + 7.0) + 5.0), kelvin(rng.choice((2200, 4000, 4500))), 11.0 * rng.uniform(0.7, 1.1), 0.26)
            lamp(ax.pt(s + 22.0, sgn * (oo - 1.0), ylow(s + 22.0) + 5.0), kelvin(rng.choice((3000, 4000, 5000))), 9.0 * rng.uniform(0.6, 1.1), 0.26)
            lamp(ax.pt(s + 22.0, sgn * 2.5, ylow(s + 22.0) + 5.2), lower, 16.0, 0.3)
    # the nearest N hero lamps -> src/world/skyline_bridge_lamps.js (regenerated on every build; world coordinates follow geo.json),
    # plus a large faint glow point per hero lamp: the rain-scattered halo around each fixture
    hero.sort(key=lambda h: h[0])
    hero = hero[:P["hero_n"]]
    for _, p, col, inten in hero:
        lamp(p, col, inten * P["glow_gain"], P["glow_size"])
    write_hero_lamps([(p, col, inten) for _, p, col, inten in hero])
    for (s0, s1) in ((P["end_b"] + 10, sA1 - 5), (sM1 + 5, P["end_m"] - 10)):
        for s in frange(s0, s1, 30.5):
            for sgn in (-1, 1):
                lamp(ax.pt(s, sgn * (oo - 1.7), ylow(s) + TD - 0.6 + 7.6), roadway, 22.0, 0.22)

    # ------------------------------------------------ traffic: upper roadways (north Manhattan-bound, south Brooklyn-bound),
    # lower centre roadway (3 lanes, Manhattan-bound); paths follow the deck profile from end to end
    def path(o, yfun, s0, s1, step=24.0):
        return [ax.pt(s, o, yfun(s) + 0.7) for s in frange(s0, s1, step)]
    upper_y = lambda s: (yup(s) if sA1 <= s <= sM1 else ylow(s) + TD - 0.6)
    for o in (8.3, 11.4):
        lane(path(o, upper_y, P["end_b"], P["end_m"]), 12.0, 38.0, True, rng)
    for o in (-8.3, -11.4):
        lane(path(o, upper_y, P["end_m"], P["end_b"]), 12.0, 42.0, False, rng)
    for o in (-3.4, 0.0, 3.4):
        lane(path(o, ylow, P["end_b"], P["end_m"]), 11.0, 46.0, True, rng)

    # ------------------------------------------------ subway: four tracks on the lower level (B/D north, N/Q south)
    tracks = [(+7.9, False), (+11.7, True), (-7.9, True), (-11.7, False)]    # (offset, toward Manhattan)
    tid0 = len(C.train_tracks.P) and int(max(w[0] for w in C.train_tracks.W)) + 1 or 0
    for k, (o, to_m) in enumerate(tracks):
        tid = tid0 + k
        ss = frange(P["end_b"] + 4, P["end_m"] - 4, 6.0)
        pts = [ax.pt(s, o, ylow(s) + 0.05) for s in ss]
        if not to_m: pts = pts[::-1]
        length = add_track(tid, pts)
        # 8-10 car trains (60 ft R160 on N/Q, 75 ft R68 on B/D); ~8 m/s on the bridge; staggered heads
        north = o > 0
        car_len, cars = P.get("car_bd", (22.8, 8)) if north else P.get("car_nq", (18.4, 10)); cars = int(cars)
        n_tr = 3
        # the first train of each track is staged so its head passes a chosen station at t = 5 s (the film's 0-10 s window);
        # the others are spread around the loop (shader: head = mod(head0 + t * v, length + 900) - 300)
        stage = P["train_stage"][k]
        for j in range(n_tr):
            v = rng.uniform(7.0, 9.5)
            if j == 0:
                d_at = (stage - (P["end_b"] + 4)) if to_m else ((P["end_m"] - 4) - stage)
                head0 = (d_at + 300.0 - 5.0 * v) % (length + 900.0)
            else:
                head0 = (j + rng.uniform(0.15, 0.85)) / n_tr * (length + 900.0)
            add_train(tid * 10 + j, tid, head0, v, cars, car_len, rng)
    return ax

if __name__ == "__main__":
    C.build_both_and_export(only="manhattan" if "--only" in C.argv else None)
