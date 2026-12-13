"""Black hot-rolled steel window generator (environment track, SPEC §13): perimeter frame, T-section mullions,
transom, muntin, steel glazing beads, glass lites (GLASS_window), a brass latch and a deep walnut sill."""
import kitchen_lib as K
from kitchen_lib import box, tube


def window(w, wall_z, G="wall"):
    x0, x1, y0, y1, gz = w["x0"], w["x1"], w["y0"], w["y1"], w["glass_z"]
    z0, z1 = gz - 0.03, gz + 0.04
    n = w["bays"]
    bays = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    fw = 0.05
    sb = dict(bevel=0.003)
    box("win_frame_l", x0, x0 + fw, y0, y1, z0, z1, "steel_black", G, **sb)
    box("win_frame_r", x1 - fw, x1, y0, y1, z0, z1, "steel_black", G, **sb)
    box("win_frame_t", x0, x1, y1 - fw, y1, z0, z1, "steel_black", G, **sb)
    box("win_frame_b", x0, x1, y0, y0 + 0.055, z0, z1, "steel_black", G, **sb)
    for i, x in enumerate(bays[1:-1]):
        box(f"win_mull_{i}", x - 0.024, x + 0.024, y0 + 0.05, y1 - fw, z0, z1, "steel_black", G, **sb)
        box(f"win_mull_fin_{i}", x - 0.006, x + 0.006, y0 + 0.05, y1 - fw, z1, z1 + 0.035, "steel_black", G, bevel=0.002)
    ty, my = w["transom_y"], w["muntin_y"]
    box("win_transom", x0 + fw, x1 - fw, ty - 0.026, ty + 0.026, z0, z1, "steel_black", G, **sb)
    box("win_transom_fin", x0 + fw, x1 - fw, ty - 0.006, ty + 0.006, z1, z1 + 0.03, "steel_black", G, bevel=0.002)
    box("win_muntin", x0 + fw, x1 - fw, my - 0.016, my + 0.016, z0 + 0.01, z1 - 0.01, "steel_black", G, **sb)
    rows = [(y0 + 0.055, my - 0.016), (my + 0.016, ty - 0.026), (ty + 0.026, y1 - fw)]
    for bi in range(n):
        xa = bays[bi] + (fw if bi == 0 else 0.024)
        xb = bays[bi + 1] - (fw if bi == n - 1 else 0.024)
        for ri, (ya, yb) in enumerate(rows):
            box(f"glass_{bi}_{ri}", xa, xb, ya, yb, gz - 0.003, gz + 0.003, "GLASS_window", "glass", bevel=0)
            bz, bw = gz + 0.003, 0.012
            for nm, a in (("l", (xa, xa + bw, ya, yb)), ("r", (xb - bw, xb, ya, yb)), ("b", (xa, xb, ya, ya + bw)), ("t", (xa, xb, yb - bw, yb))):
                box(f"bead_{bi}_{ri}_{nm}", a[0], a[1], a[2], a[3], bz, bz + 0.014, "steel_black", G, bevel=0.002, segs=2)
    # brass latch + lever on the operable lite
    lx = bays[w["latch_bay"]] - 0.06
    box("latch_plate", lx - 0.012, lx + 0.012, 1.30, 1.38, z1, z1 + 0.006, "brass", G, bevel=0.002)
    tube("latch_lever", [(lx, 1.34, z1 + 0.006), (lx, 1.34, z1 + 0.03), (lx, 1.29, z1 + 0.04), (lx, 1.25, z1 + 0.042)], 0.006, "brass", G, segs=16)
    # casement hinges on the same lite (knuckles on the mullion)
    for hy in (1.12, 1.52):
        K.lathe(f"hinge_{hy}", [(0.0, hy - 0.03), (0.007, hy - 0.03), (0.007, hy + 0.03), (0.0, hy + 0.03)], "steel_black", G, segs=16,
                cx=bays[w["latch_bay"] - 1] + 0.03, cz=z1 + 0.006)
    # deep walnut sill
    s = w["sill"]
    # window stool: thick walnut board with ears past the reveal and a rounded nosing, apron below it to the counter
    zs = wall_z + s["depth_into_room"]
    box("sill", x0 - 0.04, x1 + 0.04, y0 - s["thickness"], y0, wall_z - 0.002, zs, "walnut", "counter", bevel=0.006, segs=4,
        uv=dict(size=1.8, grain="x"), cull="-z")
    box("sill_in", x0, x1, y0 - s["thickness"], y0, gz - 0.01, wall_z, "walnut", "counter", bevel=0.003, segs=2, uv=dict(size=1.8, grain="x", offset=(0.3, 0.1)), cull="-z")
    if s.get("apron"):
        box("sill_apron", x0 - 0.02, x1 + 0.02, 0.92, y0 - s["thickness"], wall_z, wall_z + 0.018, "walnut", "counter", bevel=0.003, segs=2,
            uv=dict(size=1.8, grain="x", offset=(0.6, 0.2)), cull="-z,-y")
