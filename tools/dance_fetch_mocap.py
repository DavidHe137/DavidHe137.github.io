#!/usr/bin/env python3
"""Fetch the licensed mocap sources used by the dance track's mocap unit.

    python3 -I tools/dance_fetch_mocap.py [--out assets/src/mocap] [--only cmu,bandai,aist]

Everything lands in assets/src/mocap/ (gitignored), one directory per dataset, plus
manifest.json with the URL, size and sha256 of every file. Downloads are untrusted data:
nothing here executes them; the AIST++ pickles are later read with a restricted unpickler
(tools/blender/dance_mocap_io.py) that only rebuilds numpy arrays.

Sources (see docs/CREDITS.md and docs/agent-notes/dance-mocap.md):
  * CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu (free to use, credit
    requested: "The data used in this project was obtained from mocap.cs.cmu.edu. The
    database was created with funding from NSF EIA-0196217.")  ASF/AMC, 120 or 60 fps.
  * Bandai Namco Research Motion Dataset 1 (CC BY-NC 4.0), raw.githubusercontent.com.
  * AIST++ (CC BY 4.0) SMPL motions, GitHub release v1.0 motions.zip (storage.googleapis.com
    answers 403 through the container proxy; the release asset is reachable).
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.request
import zipfile

CMU = "http://mocap.cs.cmu.edu/subjects/{s:02d}/{f}"
# subject -> trials (dance and groove material only)
CMU_TRIALS = {
    5: [11],                       # modern dance: sideways steps
    15: [4],                       # Egyptian walk, the Dive, the Twist, the Cabbage Patch
    55: [1, 2, 12, 25, 27],        # dance/whirl, lambada, "dancing bear", dancing animal/ant
    60: [1, 2, 3, 4, 5, 6],        # salsa
    61: [1, 2, 3, 4, 5, 6],        # salsa
    85: [4],                       # breakdance fancy footwork (toprock)
    90: [30, 32],                  # russian dance, moonwalk
    93: [3, 4, 5, 6, 8],           # charleston, side-by-side, lindy hop, fancy charleston
    103: [3, 5, 6, 8],             # charleston (second dancer)
    111: [5],                      # dance
    113: [4],                      # dance
    120: [5, 6, 7],                # cartoon-style dance
    141: [12],                     # dance, twist
    142: [8],                      # stylised "happy" walk
}

BANDAI = ("https://raw.githubusercontent.com/BandaiNamcoResearchInc/"
          "Bandai-Namco-Research-Motiondataset/master/dataset/"
          "Bandai-Namco-Research-Motiondataset-1/data/{f}")
BANDAI_FILES = [
    "dataset-1_dance-long_normal_001.bvh",
    "dataset-1_dance-short_normal_001.bvh",
    "dataset-1_walk_happy_001.bvh",
    "dataset-1_walk_musical_001.bvh",
    "dataset-1_walk_childish_001.bvh",
    "dataset-1_walk_active_001.bvh",
]
BANDAI_LICENSE = ("https://raw.githubusercontent.com/BandaiNamcoResearchInc/"
                  "Bandai-Namco-Research-Motiondataset/master/dataset/"
                  "Bandai-Namco-Research-Motiondataset-1/LICENSE")

AIST_ZIP = "https://github.com/google/aistplusplus_dataset/releases/download/v1.0/motions.zip"


def fetch(url, dst, tries=4):
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "mocap-fetch/1.0"})
            with urllib.request.urlopen(req, timeout=300) as r, open(dst + ".part", "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            os.replace(dst + ".part", dst)
            return
        except Exception as e:  # noqa: BLE001
            print(f"  retry {i + 1} {url}: {e}", file=sys.stderr)
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"failed: {url}")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "assets", "src", "mocap"))
    ap.add_argument("--only", default="cmu,bandai,aist")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    only = set(a.only.split(","))
    man = {"files": []}

    def add(ds, url, dst):
        print(f"{ds}: {url}")
        fetch(url, dst)
        man["files"].append(dict(dataset=ds, url=url, path=os.path.relpath(dst, out),
                                 bytes=os.path.getsize(dst), sha256=sha(dst)))

    if "cmu" in only:
        for s, trials in CMU_TRIALS.items():
            add("cmu", CMU.format(s=s, f=f"{s:02d}.asf"), os.path.join(out, "cmu", f"{s:02d}.asf"))
            for t in trials:
                f = f"{s:02d}_{t:02d}.amc"
                add("cmu", CMU.format(s=s, f=f), os.path.join(out, "cmu", f))
    if "bandai" in only:
        add("bandai", BANDAI_LICENSE, os.path.join(out, "bandai", "LICENSE"))
        for f in BANDAI_FILES:
            add("bandai", BANDAI.format(f=f), os.path.join(out, "bandai", f))
    if "aist" in only:
        z = os.path.join(out, "aist", "motions.zip")
        add("aist", AIST_ZIP, z)
        dst = os.path.join(out, "aist", "motions")
        os.makedirs(dst, exist_ok=True)
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                base = os.path.basename(n)
                # flat extract, no paths from the archive (untrusted), pickles only
                if n.startswith("__MACOSX") or not base.endswith(".pkl") or base.startswith("."):
                    continue
                p = os.path.join(dst, base)
                if not os.path.exists(p):
                    with zf.open(n) as src, open(p, "wb") as f:
                        f.write(src.read())
    with open(os.path.join(out, "manifest.json"), "w") as f:
        json.dump(man, f, indent=1)
    print(f"ok: {len(man['files'])} files -> {out}")


if __name__ == "__main__":
    main()
