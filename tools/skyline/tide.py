#!/usr/bin/env python3
"""Derive the river surface from geo.json's "moment" block (SPEC §21: time and tide are data, not constants).

    python3 tools/skyline/tide.py                 # read geo.moment, fetch NOAA prediction, rewrite geo.river (+ print)
    python3 tools/skyline/tide.py --at "2026-11-18 19:40"   # also set moment.local first
    python3 tools/skyline/tide.py --dry           # print only

Source: NOAA CO-OPS astronomical tide predictions, station geo.moment.tide_station (8518750 The Battery), datum NAVD,
local standard/daylight time, 6-min interval; linearly interpolated to the minute. + moment.tide_offset_m (East River lag fudge).
Raw responses cached in assets/src/skyline/tide_<date>.json. world y = navd88 + geo.vertical.y_offset.
"""
import argparse, json, os, urllib.parse, urllib.request
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
GEO_P = os.path.join(HERE, "geo.json")
SRC = os.path.join(ROOT, "assets", "src", "skyline")
API = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"


def noaa(station, begin, end, interval, path):
    if os.path.exists(path):
        return json.load(open(path))
    q = dict(product="predictions", station=station, begin_date=begin, end_date=end, datum="NAVD", time_zone="lst_ldt",
             units="metric", interval=interval, format="json", application="skyline_diorama")
    j = json.load(urllib.request.urlopen(API + urllib.parse.urlencode(q), timeout=60))
    if "predictions" not in j: raise RuntimeError(j)
    os.makedirs(SRC, exist_ok=True); json.dump(j, open(path, "w"))
    return j


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--at"); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
    G = json.load(open(GEO_P)); M = G["moment"]
    if a.at: M["local"] = a.at.replace("T", " ")[:16]
    t = datetime.strptime(M["local"], "%Y-%m-%d %H:%M"); st = M["tide_station"]
    day = t.strftime("%Y%m%d")
    six = noaa(st, (t - timedelta(minutes=12)).strftime("%Y%m%d %H:%M"), (t + timedelta(minutes=12)).strftime("%Y%m%d %H:%M"), "6",
               os.path.join(SRC, f"tide_{st}_{t.strftime('%Y%m%d_%H%M')}.json"))["predictions"]
    hilo = noaa(st, day, day, "hilo", os.path.join(SRC, f"tide_{st}_{day}_hilo.json"))["predictions"]
    pts = [(datetime.strptime(p["t"], "%Y-%m-%d %H:%M"), float(p["v"])) for p in six]
    lo = max((p for p in pts if p[0] <= t), key=lambda p: p[0]); hi = min((p for p in pts if p[0] >= t), key=lambda p: p[0])
    f = 0 if hi[0] == lo[0] else (t - lo[0]).total_seconds() / (hi[0] - lo[0]).total_seconds()
    navd = lo[1] + f * (hi[1] - lo[1]) + M.get("tide_offset_m", 0.0)
    trend = "rising" if pts[-1][1] > pts[0][1] else "falling"
    R = G["river"]; yo = G["vertical"]["y_offset"]
    R["navd88_m"] = round(navd, 3); R["y"] = round(navd + yo, 2); R["trend"] = trend
    R["hilo_navd88_m"] = [{"t": p["t"], "v": float(p["v"]), "type": p["type"]} for p in hilo]
    R["moment"] = f"{M['local']} {M['tz']} ({trend}; derived by tools/skyline/tide.py from geo.moment)"
    print(f"{M['local']} {M['tz']}: {navd:+.3f} m NAVD88 -> river y {R['y']} ({trend})")
    if not a.dry:
        json.dump(G, open(GEO_P, "w"), indent=2); print("updated", GEO_P)


if __name__ == "__main__":
    main()
