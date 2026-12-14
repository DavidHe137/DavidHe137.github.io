#!/usr/bin/env python3
"""HDR probes -> SH9 irradiance + tiny env maps (SPEC §25b "Lighting data").

Usage: python3 -I tools/env_diet.py [--probe-w 128] [--refl-w 192]
Reads  assets/hdri/kitchen_probe.hdr, assets/hdri/kitchen_window_reflection.hdr (equirect RGBE, the masters).
Writes assets/env/env.json            SH9 (L2) coefficients per probe, scene-linear, three.js SphericalHarmonics3
                                      order (coefficients[0..8] = L00, L1-1, L10, L11, L2-2, L2-1, L20, L21, L22),
                                      already containing the radiance projection (use THREE.LightProbe: sh.fromArray).
       assets/env/<name>_<w>.hdr      equirect RGBE (RLE), area-downsampled: drop-in for HDRLoader/PMREM.
The probe is ~(0,1.1,-0.2); the window-reflection box/capture stays in assets/textures/lightmaps/lightmaps.json.
"""
import json, os, struct, sys
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
args = dict(zip(sys.argv[1::2], sys.argv[2::2]))
PROBE_W = int(args.get("--probe-w", 128)); REFL_W = int(args.get("--refl-w", 192))

def read_hdr(path):
    data = open(path, "rb").read()
    i = data.index(b"\n\n") + 2
    j = data.index(b"\n", i); dims = data[i:j].split(); i = j + 1
    h, w = int(dims[1]), int(dims[3])
    out = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        if data[i] == 2 and data[i + 1] == 2:
            i += 4
            for c in range(4):
                x = 0
                while x < w:
                    n = data[i]; i += 1
                    if n > 128:
                        n -= 128; out[y, x:x + n, c] = data[i]; i += 1
                    else:
                        out[y, x:x + n, c] = np.frombuffer(data, np.uint8, n, i); i += n
                    x += n
        else:
            out[y] = np.frombuffer(data, np.uint8, w * 4, i).reshape(w, 4); i += w * 4
    e = out[..., 3].astype(np.float64)
    f = np.where(e > 0, np.ldexp(1.0, (e - 136).astype(int)), 0.0)
    return out[..., :3] * f[..., None]

def write_hdr(path, img):
    h, w, _ = img.shape
    m = img.max(-1)
    mant, ex = np.frexp(m)
    scale = np.where(m > 1e-32, mant * 256.0 / np.maximum(m, 1e-32), 0)
    rgbe = np.zeros((h, w, 4), np.uint8)
    rgbe[..., :3] = np.clip(img * scale[..., None], 0, 255).astype(np.uint8)
    rgbe[..., 3] = np.where(m > 1e-32, ex + 128, 0)
    buf = bytearray(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n" % (h, w))
    for y in range(h):
        buf += bytes([2, 2, w >> 8, w & 255])
        for c in range(4):
            row = rgbe[y, :, c]; x = 0
            while x < w:  # runs of >=3 equal bytes, otherwise literals (max 128)
                r = 1
                while x + r < w and r < 127 and row[x + r] == row[x]: r += 1
                if r >= 3:
                    buf += bytes([128 + r, row[x]]); x += r; continue
                s = x
                while x < w and x - s < 128:
                    if x + 2 < w and row[x] == row[x + 1] == row[x + 2]: break
                    x += 1
                buf += bytes([x - s]) + row[s:x].tobytes()
    open(path, "wb").write(buf)

def downsample(img, w):
    """Box filter to w x w/2 (exact 2:1 equirect) via PIL float images, one channel at a time."""
    from PIL import Image
    return np.stack([np.asarray(Image.fromarray(img[..., c].astype(np.float32), "F").resize((w, w // 2), Image.BOX)) for c in range(3)], -1)

def sh9(img):
    """Project equirect radiance onto real SH (three.js convention: y up, u=0 at -x like PMREM equirect)."""
    H, W, _ = img.shape
    v = (np.arange(H) + 0.5) / H; u = (np.arange(W) + 0.5) / W
    theta = v[:, None] * np.pi           # 0 at top (+y)
    phi = (u[None, :] - 0.5) * 2 * np.pi  # three equirect: dir = (-cos? ) -> matches equirectUv: u = atan(d.z,d.x)/(2pi)+0.5
    y = np.cos(theta) * np.ones_like(phi)
    x = np.sin(theta) * np.cos(phi); z = np.sin(theta) * np.sin(phi)
    dw = (2 * np.pi / W) * (np.pi / H) * np.sin(theta) * np.ones_like(phi)
    basis = [0.282095 * np.ones_like(x), 0.488603 * y, 0.488603 * z, 0.488603 * x,
             1.092548 * x * y, 1.092548 * y * z, 0.315392 * (3 * z * z - 1), 1.092548 * x * z, 0.546274 * (x * x - y * y)]
    return [[float((img[..., c] * b * dw).sum()) for c in range(3)] for b in basis]

out = {"version": 1, "note": "SH9 radiance projection, three.js SphericalHarmonics3 order; LightProbe(sh) gives irradiance/pi like three. Direction convention = three's equirect (u = atan(dir.z, dir.x)/2pi + 0.5, v from +y).", "probes": {}}
for name, w in (("kitchen_probe", PROBE_W), ("kitchen_window_reflection", REFL_W)):
    src = os.path.join(ROOT, "assets/hdri", name + ".hdr")
    img = read_hdr(src)
    small = downsample(img, w)
    dst = os.path.join(ROOT, "assets/env", f"{name}_{w}.hdr")
    write_hdr(dst, small.astype(np.float32))
    out["probes"][name] = {"src": f"assets/hdri/{name}.hdr", "env": f"assets/env/{name}_{w}.hdr", "size": [small.shape[1], small.shape[0]],
                           "sh9": [[round(c, 5) for c in co] for co in sh9(img)], "mean": [round(float(c), 5) for c in img.reshape(-1, 3).mean(0)]}
    print(name, img.shape, "->", small.shape, os.path.getsize(src), "->", os.path.getsize(dst))
# probe positions (equirect capture points) and the realtime rig, so the lean path needs no other lighting file
lm = json.load(open(os.path.join(ROOT, "assets/textures/lightmaps/lightmaps.json")))
lj = json.load(open(os.path.join(ROOT, "assets/textures/lightmaps/lights.json")))
out["probes"]["kitchen_probe"]["position"] = lm.get("probe", {}).get("position")
out["probes"]["kitchen_window_reflection"]["position"] = lm.get("windowReflection", {}).get("capture")
out["probes"]["kitchen_window_reflection"]["note"] = "also usable as the 'window_side' SH probe (captured at the window side of the room)"
out["exposure_ref"] = lm.get("exposure")  # the exposure the bake/lightmaps were graded at (toneMappingExposure 2.0 = AgX +1 stop)
rt = [l for l in lj.get("realtime", []) if l.get("enabled", True)]
out["key"] = next((l for l in rt if l["name"] == "pendant_0"), None)
out["key_note"] = "pendant_0 (pendant_1 mirrors it at x=+0.55); spot, three.js units as lights.json 'units'"
out["realtime"] = rt
out["light_units"] = lj.get("units")
json.dump(out, open(os.path.join(ROOT, "assets/env/env.json"), "w"), indent=1)
