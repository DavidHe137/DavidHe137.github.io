"""Drop redundant keyframes from a GLB's animations (no dependencies; plain Python 3).

A key is redundant when linear interpolation (slerp for rotations is approximated by nlerp, fine
at 30 fps) between its kept neighbours reproduces it within `tol`. The first and last key of every
channel are always kept, so no channel disappears (the exporter's optimize_animation_size can drop
constant channels, which would leave a bone at whatever the previous clip set). Only LINEAR samplers
are touched; STEP / CUBICSPLINE pass through. Accessor data is re-packed into a fresh buffer.

Usage: python3 tools/blender/anim_resample.py in.glb [out.glb] [--tol 1e-4]
"""
import json
import math
import struct
import sys

COMP = {5126: ("f", 4), 5123: ("H", 2), 5125: ("I", 4), 5121: ("B", 1), 5122: ("h", 2), 5120: ("b", 1)}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def read_glb(path):
    b = open(path, "rb").read()
    magic, ver, length = struct.unpack_from("<III", b, 0)
    assert magic == 0x46546C67, "not a GLB"
    off, js, binc = 12, None, b""
    while off < length:
        clen, ctype = struct.unpack_from("<II", b, off)
        chunk = b[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode("utf8"))
        elif ctype == 0x004E4942:
            binc = chunk
        off += 8 + clen
    return js, binc


def write_glb(path, js, binc):
    j = json.dumps(js, separators=(",", ":")).encode("utf8")
    j += b" " * ((4 - len(j) % 4) % 4)
    binc += b"\0" * ((4 - len(binc) % 4) % 4)
    total = 12 + 8 + len(j) + 8 + len(binc)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(j), 0x4E4F534A) + j)
        f.write(struct.pack("<II", len(binc), 0x004E4942) + binc)


def read_acc(js, binc, i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    fmt, size = COMP[a["componentType"]]
    n = NCOMP[a["type"]]
    stride = bv.get("byteStride") or size * n
    base = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    out = []
    for k in range(a["count"]):
        out.append(struct.unpack_from("<" + fmt * n, binc, base + k * stride))
    return out, a


def reduce(times, vals, tol, is_rot):
    """greedy: keep a key when the straight line from the last kept key to the next key misses it"""
    n = len(times)
    if n <= 2:
        return list(range(n))
    keep = [0]
    for i in range(1, n - 1):
        a, b = keep[-1], i + 1
        ta, tb = times[a], times[b]
        ok = True
        for j in range(a + 1, b):
            u = (times[j] - ta) / max(1e-9, tb - ta)
            p = [vals[a][c] + (vals[b][c] - vals[a][c]) * u for c in range(len(vals[j]))]
            if is_rot:
                L = math.sqrt(sum(x * x for x in p)) or 1.0
                p = [x / L for x in p]
                # q and -q are the same rotation
                if sum(p[c] * vals[j][c] for c in range(4)) < 0:
                    p = [-x for x in p]
            if max(abs(p[c] - vals[j][c]) for c in range(len(p))) > tol:
                ok = False
                break
        if not ok:
            keep.append(i)
    keep.append(n - 1)
    return keep


def main():
    args = [x for x in sys.argv[1:]]
    tol = 1e-4
    if "--tol" in args:
        k = args.index("--tol")
        tol = float(args[k + 1])
        del args[k:k + 2]
    run(args[0], args[1] if len(args) > 1 else args[0], tol)


def run(src, dst=None, tol=1e-4):
    dst = dst or src
    js, binc = read_glb(src)
    # accessors used by animation samplers
    anim_acc = set()
    jobs = []  # (sampler, path)
    for an in js.get("animations", []):
        for ch in an["channels"]:
            s = an["samplers"][ch["sampler"]]
            jobs.append((s, ch["target"].get("path")))
            anim_acc.add(s["input"])
            anim_acc.add(s["output"])
    # new accessor payloads: accessor index -> (bytes, count, min, max)
    payload = {}
    before = after = 0
    seen = {}
    bytes_acc = {}
    for s, path in jobs:
        key = (s["input"], s["output"])
        if key in seen:
            s["input"], s["output"] = seen[key]
            continue
        times, _ = read_acc(js, binc, s["input"])
        vals, aout = read_acc(js, binc, s["output"])
        times = [t[0] for t in times]
        before += len(times)
        if s.get("interpolation", "LINEAR") != "LINEAR" or aout["componentType"] != 5126 or len(vals) != len(times):
            keep = list(range(len(times)))
        else:
            keep = reduce(times, vals, tol, path == "rotation")
        after += len(keep)
        # fresh accessors (an input may be shared by several samplers with different keep sets)
        tb = struct.pack("<" + "f" * len(keep), *[times[k] for k in keep])
        ti = bytes_acc.get(tb)
        if ti is None:  # identical key times are shared (all two-key constant channels of a clip, ...)
            ti = bytes_acc[tb] = len(js["accessors"])
            js["accessors"].append({"componentType": 5126, "type": "SCALAR", "count": len(keep), "min": [times[keep[0]]], "max": [times[keep[-1]]]})
            payload[ti] = tb
        n = len(vals[0])
        ob = struct.pack("<" + "f" * (len(keep) * n), *[v for k in keep for v in vals[k]])
        oi = bytes_acc.get((aout["type"], ob))
        if oi is None:
            oi = bytes_acc[(aout["type"], ob)] = len(js["accessors"])
            js["accessors"].append({"componentType": 5126, "type": aout["type"], "count": len(keep)})
            payload[oi] = ob
        seen[key] = (ti, oi)
        s["input"], s["output"] = ti, oi
    # rebuild: keep non-animation accessors' views, drop the old animation ones, append new
    used_views = set()
    for i, a in enumerate(js["accessors"]):
        if i in anim_acc or i in payload:
            continue
        if "bufferView" in a:
            used_views.add(a["bufferView"])
    for key in ("images",):
        for im in js.get(key, []):
            if "bufferView" in im:
                used_views.add(im["bufferView"])
    newbin = bytearray()
    views, vmap = [], {}
    for vi, bv in enumerate(js.get("bufferViews", [])):
        if vi not in used_views:
            continue
        while len(newbin) % 4:
            newbin += b"\0"
        o = bv.get("byteOffset", 0)
        data = binc[o:o + bv["byteLength"]]
        nb = dict(bv, byteOffset=len(newbin))
        newbin += data
        vmap[vi] = len(views)
        views.append(nb)
    for i, a in enumerate(js["accessors"]):
        if i in payload:
            while len(newbin) % 4:
                newbin += b"\0"
            views.append({"buffer": 0, "byteOffset": len(newbin), "byteLength": len(payload[i])})
            newbin += payload[i]
            a["bufferView"] = len(views) - 1
            a.pop("byteOffset", None)
        elif "bufferView" in a and a["bufferView"] in vmap:
            a["bufferView"] = vmap[a["bufferView"]]
    for im in js.get("images", []):
        if "bufferView" in im:
            im["bufferView"] = vmap[im["bufferView"]]
    # drop orphaned old animation accessors by compacting the list
    live = [i for i in range(len(js["accessors"])) if i not in anim_acc or i in payload]
    amap = {old: new for new, old in enumerate(live)}
    js["accessors"] = [js["accessors"][i] for i in live]
    for an in js.get("animations", []):
        for s in an["samplers"]:
            s["input"], s["output"] = amap[s["input"]], amap[s["output"]]
    for m in js.get("meshes", []):
        for p in m["primitives"]:
            p["attributes"] = {k: amap[v] for k, v in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = amap[p["indices"]]
            for t in p.get("targets", []):
                for k in t:
                    t[k] = amap[t[k]]
    for sk in js.get("skins", []):
        if "inverseBindMatrices" in sk:
            sk["inverseBindMatrices"] = amap[sk["inverseBindMatrices"]]
    js["bufferViews"] = views
    js["buffers"] = [{"byteLength": len(newbin)}]
    write_glb(dst, js, bytes(newbin))
    print(f"ANIM_RESAMPLE keys {before} -> {after} ({100 * after / max(1, before):.0f}%), {len(binc) / 1e6:.2f} MB -> {len(newbin) / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
