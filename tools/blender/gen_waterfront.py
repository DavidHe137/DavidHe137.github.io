"""Manhattan waterfront generator (owner: skyline lead): FDR Drive (viaduct + grade), its lamps and traffic,
the East River esplanade lamps, the bulkhead wall and the piers. Built from the data unit's footprints.json
(`fdr` LION centrelines with level codes, `piers`, `shoreline.mn`) and tools/skyline/geo.json.

    build(rng, footprints=None) -> writes skyline_lib.city / lines / lights / traffic
    blender -b -P tools/blender/gen_waterfront.py -- --out assets/build/waterfront.glb      (standalone preview)

Tunables are in PARAMS (data over code, SPEC §21).
"""
import json, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

PARAMS = {
    "viaduct_deck_above_ground": 7.5,    # m, FDR elevated deck (LION level 17/21) under the Brooklyn Bridge / South St
    "lamp_spacing": [24.0, 42.0],        # m, random range between FDR lamp poles
    "lamp_led_share": 0.45,              # NYC is mid-way through its LED conversion: mix of sodium and 3000-4000K LED
    "esplanade_lamp_spacing": 22.0,      # m, East River Esplanade lamps along the bulkhead
    "cars_per_km_lane": 70,              # 19:40 on a wet Wednesday: steady, bunched in platoons (FDR carries ~170k vehicles/day)
    "car_speed": [11.0, 19.0],           # m/s
    "pier_lamp_spacing": 30.0,
    "max_dist": 3000.0,                  # m, skip waterfront lights beyond this (hidden or sub-pixel)
}
SODIUM = (1.0, 0.52, 0.18)
LED = (0.92, 0.95, 1.0)
LED_WARM = (1.0, 0.82, 0.62)


def _load():
    geo = json.load(open(os.path.join(ROOT, "tools/skyline/geo.json")))
    fp = json.load(open(os.path.join(ROOT, "assets/data/skyline/footprints.json")))
    return geo, fp


def _seg_points(line, step):
    """Resample a polyline every ~step metres; yields (x, z, tangent_x, tangent_z)."""
    out = []
    for i in range(len(line) - 1):
        (x0, z0), (x1, z1) = line[i], line[i + 1]
        L = math.hypot(x1 - x0, z1 - z0)
        if L < 1e-3: continue
        n = max(1, int(L / step))
        for k in range(n):
            t = k / n
            out.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, (x1 - x0) / L, (z1 - z0) / L))
    return out


def build(rng=None, footprints=None, verbose=True):
    import skyline_lib as SL
    rng = rng or random.Random(23)
    SL.R = rng
    geo, fp = _load()
    if footprints: fp = footprints
    gy = geo["manhattan_ground_y"]
    wy = geo["river"]["y"]
    P = PARAMS
    bid = SL.nid()
    nl = nt = 0
    # ---- FDR: viaduct segments get a deck + columns; every segment gets lamps and traffic
    for f in fp.get("fdr", []):
        line = f["line"]
        lv = [int(v) for v in f.get("lv", ["13", "13"])]
        elevated = [v in (17, 21) for v in lv]
        under = all(v == 9 for v in lv)
        lanes = max(1, int(f.get("lanes") or 2))
        width = max(6.0, float(f.get("w_ft") or 30) * 0.3048)
        def yat(t):
            e0 = gy + (P["viaduct_deck_above_ground"] if elevated[0] else (-4.0 if under else 0.2))
            e1 = gy + (P["viaduct_deck_above_ground"] if elevated[-1] else (-4.0 if under else 0.2))
            return e0 + (e1 - e0) * t
        total = sum(math.hypot(line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1]) for i in range(len(line) - 1))
        if total < 1: continue
        acc = 0.0
        for i in range(len(line) - 1):
            (x0, z0), (x1, z1) = line[i], line[i + 1]
            L = math.hypot(x1 - x0, z1 - z0)
            if L < 1e-3: continue
            ya, yb = yat(acc / total), yat((acc + L) / total)
            acc += L
            if ya > gy + 2 or yb > gy + 2:
                SL.beam(SL.city, (x0, ya - 0.9, z0), (x1, yb - 0.9, z1), width, 1.8, SL.info(bid, SL.T_METAL, gy, gy + 9))
                n = max(1, int(L / 22))
                for k in range(n + 1):
                    t = k / n
                    px, pz, py = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, ya + (yb - ya) * t
                    if py - gy > 3:
                        SL.beam(SL.city, (px, gy, pz), (px, py - 1.8, pz), 1.1, 1.1, SL.info(bid, SL.T_METAL, gy, gy + 9))
        if under: continue   # the underpass is hidden from Brooklyn
        # lamps: alternate sides, mixed sodium / LED, varied spacing and brightness
        side = 1
        for (x, z, tx, tz) in _seg_points(line, rng.uniform(*P["lamp_spacing"])):
            if rng.random() < 0.15: continue   # a few out, a few missing
            nx, nz = -tz * side, tx * side
            led = rng.random() < P["lamp_led_share"]
            col = (LED if rng.random() < 0.6 else LED_WARM) if led else SODIUM
            t = 0.5
            y = yat(t) + (10.5 if not led else 9.5)
            SL.light((x + nx * (width / 2 + 0.5), y, z + nz * (width / 2 + 0.5)), col, rng.uniform(14, 26), 0.5)
            SL.lines.strip([(x + nx * (width / 2 + 0.8), y - 9.5, z + nz * (width / 2 + 0.8)), (x + nx * (width / 2 + 0.8), y, z + nz * (width / 2 + 0.8))], (0.18, 0.0, 0.0))
            side = -side
            nl += 1
        # traffic: lanes in both directions unless one-way ("FT"/"TF")
        dirs = {"FT": [1], "TF": [-1]}.get(f.get("dir"), [1, -1])
        for d in dirs:
            for lane in range(lanes if len(dirs) == 1 else max(1, lanes // 2)):
                off = (lane + 0.5) * 3.2 * (1 if d > 0 else -1) * (0.5 if len(dirs) == 1 else 1)
                pts = line if d > 0 else line[::-1]
                for i in range(len(pts) - 1):
                    (x0, z0), (x1, z1) = pts[i], pts[i + 1]
                    L = math.hypot(x1 - x0, z1 - z0)
                    if L < 1: continue
                    nx, nz = -(z1 - z0) / L, (x1 - x0) / L
                    t0 = (sum(math.hypot(pts[j + 1][0] - pts[j][0], pts[j + 1][1] - pts[j][1]) for j in range(i))) / total
                    t1 = t0 + L / total
                    if d < 0: t0, t1 = 1 - t0, 1 - t1
                    a = (x0 + nx * off, yat(t0) + 0.8, z0 + nz * off)
                    b = (x1 + nx * off, yat(t1) + 0.8, z1 + nz * off)
                    # platoons: cars bunch up behind lights and slower cars, with gaps between groups (not evenly beaded)
                    n_cars = max(0, int(L / 1000 * P["cars_per_km_lane"] + rng.random()))
                    speed = rng.uniform(*P["car_speed"])   # one speed per lane segment, so platoons hold together
                    while n_cars > 0:
                        k = min(n_cars, rng.randint(2, 8)); head = rng.random()
                        for c in range(k):
                            ph = (head - c * rng.uniform(14.0, 24.0) / L) % 1.0
                            SL.traffic.add(a, _TDIR=(b[0] - a[0], b[1] - a[1], b[2] - a[2]), _TP=(speed, ph, 1.0 if d > 0 else 0.0))
                            nt += 1
                        n_cars -= k
    # ---- esplanade railing + lamps along the Manhattan shore (the bulkhead face itself comes from gen_facade's ground)
    for ring in fp.get("shoreline", {}).get("mn", []):
        near_pts = [p for p in ring if math.hypot(*p) < P["max_dist"]]
        if len(near_pts) > 1:
            SL.lines.strip([(x, gy + 1.1, z) for x, z in near_pts], (0.06, 0.0, 0.0))      # top rail
            SL.lines.strip([(x, gy + 0.55, z) for x, z in near_pts], (0.04, 0.0, 0.0))     # mid rail
        for (x, z, tx, tz) in _seg_points(ring, P["esplanade_lamp_spacing"]):
            if rng.random() < 0.2 or math.hypot(x, z) > P["max_dist"]: continue
            SL.light((x, gy + 4.2, z), LED_WARM if rng.random() < 0.7 else SODIUM, rng.uniform(8, 14), 0.35)
            nl += 1
    # ---- piers: decks, edge lamps, a few sheds
    for p in fp.get("piers", []):
        if p.get("side") != "mn" or math.hypot(*p["poly"][0]) > P["max_dist"]: continue
        poly = [tuple(v) for v in p["poly"]]
        deck = p.get("deck_y", gy - 0.3)
        SL.prism(SL.city, poly, wy - 1.0, deck, SL.info(bid, SL.T_ROOF, wy - 1, deck))
        if p.get("area", 0) > 1500 and rng.random() < 0.5:
            cx = sum(v[0] for v in poly) / len(poly); cz = sum(v[1] for v in poly) / len(poly)
            sc = 0.6
            SL.prism(SL.city, [(cx + (x - cx) * sc, cz + (z - cz) * sc) for x, z in poly], deck, deck + rng.uniform(5, 9), SL.info(bid, SL.T_ROOF, deck, deck + 9))
        for (x, z, tx, tz) in _seg_points(poly + [poly[0]], P["pier_lamp_spacing"]):
            if rng.random() < 0.35: continue
            SL.light((x, deck + 4.5, z), LED_WARM, rng.uniform(6, 12), 0.35)
            nl += 1
    if verbose: print(f"WATERFRONT fdr={len(fp.get('fdr', []))} lamps={nl} cars={nt}")


if __name__ == "__main__":
    import skyline_lib as SL
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.join(ROOT, argv[argv.index("--out") + 1] if "--out" in argv else "assets/build/waterfront.glb")
    build()
    SL.export_all(out)
    print("wrote", out)
