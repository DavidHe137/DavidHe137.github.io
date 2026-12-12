#!/usr/bin/env python3
"""Top-down verification plot of assets/data/skyline/footprints.json in world xz (and optionally a zoomed near field).

    python3 tools/skyline/plot_topdown.py [--out docs/shots/skyline/data/topdown.jpg] [--near]
"""
import argparse, json, math, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from matplotlib.collections import PatchCollection

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from geo import GEO, to_world  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data", default=os.path.join(ROOT, "assets/data/skyline/footprints.json"))
ap.add_argument("--out", default=os.path.join(ROOT, "docs/shots/skyline/data/topdown.jpg"))
ap.add_argument("--near", action="store_true", help="zoom to the 450 m near field")
a = ap.parse_args()
D = json.load(open(a.data))
fig, ax = plt.subplots(figsize=(16, 16) if not a.near else (14, 14), dpi=100)
ax.set_facecolor("#0e1620")
for w in D["water"][:6]:
    ax.add_patch(MPoly(w["poly"], closed=True, fc="#1b3550", ec="none", zorder=0))
for p in D["piers"]:
    ax.add_patch(MPoly(p["poly"], closed=True, fc="#6d5a46", ec="#9c8268", lw=0.3, zorder=1))
for side, col in (("mn", "#4fc3f7"), ("bk", "#ffb74d")):
    for ln in D["shoreline"][side]:
        xs, zs = zip(*ln); ax.plot(xs, zs, color=col, lw=0.8, zorder=2)
for f in D["fdr"]:
    xs, zs = zip(*f["line"]); ax.plot(xs, zs, color="#e53935", lw=1.2, zorder=3)
cm = plt.get_cmap("viridis")
patches = []; cols = []
for b in D["buildings"]:
    patches.append(MPoly(b["poly"], closed=True))
    cols.append(min(1.0, math.log10(max(b["height"], 3)) / math.log10(450)))
pc = PatchCollection(patches, cmap=cm, lw=0.15, edgecolor="#000000", zorder=4)
pc.set_array(cols); pc.set_clim(0, 1); ax.add_collection(pc)
for b in D["buildings"]:
    if b.get("name"):
        xs = [p[0] for p in b["poly"]]; zs = [p[1] for p in b["poly"]]
        ax.annotate(b["name"], (sum(xs) / len(xs), sum(zs) / len(zs)), color="white", fontsize=7, zorder=6)
# bridges (pointer only) + frustum
for k, v in GEO["landmark_world_xz"].items():
    if k.startswith("_"): continue
    x, z = v
    ax.plot(x, z, "s", color="#ff4081", ms=6, zorder=7); ax.annotate(k.replace("_", " "), (x, z), color="#ff80ab", fontsize=7, zorder=7)
fr = D["frustum"]; ax0, az1 = fr["az"]; ap_ = fr["apex"]; R = fr["r_far"]
for t in (ax0, az1):
    ax.plot([ap_[0], ap_[0] + R * math.sin(math.radians(t))], [ap_[1], ap_[1] - R * math.cos(math.radians(t))], color="#ffffff", lw=0.6, ls="--")
ax.plot(0, 0, "*", color="yellow", ms=14, zorder=8)
ax.set_aspect("equal")
if a.near:
    ax.set_xlim(-450, 450); ax.set_ylim(-500, 150)
else:
    ax.set_xlim(-4800, 3000); ax.set_ylim(-6200, 300)
ax.invert_yaxis()  # world -z (outside) up on the page
ax.set_title(f"footprints.json top-down (world x right, -z up; bearing of -z = {GEO['bearing_neg_z_deg']} deg)  {len(D['buildings'])} buildings", color="w")
ax.tick_params(colors="#889")
os.makedirs(os.path.dirname(a.out), exist_ok=True)
fig.savefig(a.out, dpi=100, facecolor="#0e1620", pil_kwargs={"quality": 85}, bbox_inches="tight")
print("wrote", a.out)
