#!/usr/bin/env python3
"""Manifest-driven downloader for CC0 sources (SPEC §5).

Usage:
    python3 tools/fetch_assets.py                 # fetch everything in tools/assets_manifest.json
    python3 tools/fetch_assets.py wood_floor ...  # fetch only these ids
    python3 tools/fetch_assets.py --list          # show the manifest
    python3 tools/fetch_assets.py --track props   # only entries tagged for one track

Everything lands in assets/src/<source>/<id>/ (gitignored) and is skipped when already present
(md5-checked for Poly Haven). Add an asset by appending one entry to tools/assets_manifest.json:

    {"id": "wood_floor", "source": "polyhaven", "kind": "texture", "res": "2k",
     "maps": ["Diffuse", "nor_gl", "Rough", "AO", "Displacement"], "track": "environment",
     "use": "floor planks"}

Sources:
  polyhaven  kind = texture | hdri | model.  textures: maps are Poly Haven map keys (Diffuse, nor_gl,
             Rough, AO, Displacement, arm, Metal, ...), fmt jpg|png|exr (default jpg).
             hdri: fmt hdr|exr (default hdr).  model: downloads the gltf bundle (+ textures) at `res`.
  ambientcg  any material/hdri id; downloads <res>-<fmt> zip (res like 2K, fmt JPG|PNG) and extracts it.
Remember to add a row to docs/CREDITS.md for each new asset.
"""
import hashlib
import io
import json
import os
import sys
import time
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "tools", "assets_manifest.json")
OUT = os.path.join(ROOT, "assets", "src")
UA = {"User-Agent": "kitchen-diorama-asset-fetcher/1.0"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            print(f"  retry {url}: {e}")
            time.sleep(2 ** i)


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_file(url, path, want_md5=None):
    if os.path.exists(path) and (not want_md5 or md5(path) == want_md5):
        return False
    save(path, get(url))
    return True


def polyhaven(e):
    files = json.loads(get(f"https://api.polyhaven.com/files/{e['id']}"))
    d = os.path.join(OUT, "polyhaven", e["id"])
    res = e.get("res", "2k")
    n = 0
    if e.get("kind", "texture") == "hdri":
        fmt = e.get("fmt", "hdr")
        f = files["hdri"][res][fmt]
        n += fetch_file(f["url"], os.path.join(d, os.path.basename(f["url"])), f.get("md5"))
    elif e["kind"] == "model":
        g = files["gltf"][res]["gltf"]
        n += fetch_file(g["url"], os.path.join(d, os.path.basename(g["url"])), g.get("md5"))
        for rel, f in g.get("include", {}).items():
            n += fetch_file(f["url"], os.path.join(d, rel), f.get("md5"))
    else:
        fmt = e.get("fmt", "jpg")
        for m in e.get("maps", ["Diffuse", "nor_gl", "Rough", "AO"]):
            if m not in files:
                print(f"  ! {e['id']} has no map {m} (has {sorted(files)})")
                continue
            f = files[m][res].get(fmt) or files[m][res].get("jpg") or files[m][res].get("png")
            n += fetch_file(f["url"], os.path.join(d, os.path.basename(f["url"])), f.get("md5"))
    return d, n


def ambientcg(e):
    res, fmt = e.get("res", "2K"), e.get("fmt", "JPG")
    d = os.path.join(OUT, "ambientcg", e["id"])
    stamp = os.path.join(d, f".{res}-{fmt}")
    if os.path.exists(stamp):
        return d, 0
    data = get(f"https://ambientcg.com/get?file={e['id']}_{res}-{fmt}.zip")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist():
            name = os.path.basename(info.filename)
            if not name or name.startswith("."):
                continue  # never write outside d, flatten folders
            save(os.path.join(d, name), z.read(info))
    save(stamp, b"")
    return d, 1


SOURCES = {"polyhaven": polyhaven, "ambientcg": ambientcg}


def main(argv):
    manifest = json.load(open(MANIFEST))
    entries = manifest["assets"]
    if "--list" in argv:
        for e in entries:
            print(f"{e['source']:10} {e.get('kind','texture'):8} {e['id']:32} {e.get('track',''):12} {e.get('use','')}")
        return
    ids = []
    if "--track" in argv:
        i = argv.index("--track")
        entries = [e for e in entries if e.get("track") == argv[i + 1]]
        argv = argv[:i] + argv[i + 2:]
    ids = [a for a in argv if not a.startswith("--")]
    if ids:
        entries = [e for e in entries if e["id"] in ids]
    for e in entries:
        d, n = SOURCES[e["source"]](e)
        print(f"{'got ' if n else 'have'} {e['source']}/{e['id']} -> {os.path.relpath(d, ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
