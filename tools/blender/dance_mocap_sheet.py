"""Compose contact sheets (JPEG, 1600 px wide) from dance_mocap_render.py frames.

    python3 -I tools/blender/dance_mocap_sheet.py --meta assets/build/mocap_meta.json \
        --frames assets/build/mocap_frames --out docs/shots/dance/mocap

Each sheet: title + source/credit, a beat timeline (beat ticks, downbeats, accents, foot
contacts L/R), then the rat on every half beat (front 3/4 rows, then side rows). Accent cells
get an orange bar, downbeats a dark one.
"""
import argparse
import glob
import json
import os

from PIL import Image, ImageDraw, ImageFont

W = 1600
CW, CH = 200, 400


def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def sheet(name, m, fdir, out):
    beats = m["beats"]
    fr = sorted(glob.glob(os.path.join(fdir, "front_*.png")))
    n = len(fr)
    step = beats / n
    per_row = 8
    rows = (n + per_row - 1) // per_row
    views = [v for v in ("front", "threeq", "side") if glob.glob(os.path.join(fdir, f"{v}_*.png"))]
    H = 170 + rows * len(views) * (CH + 18) + 10
    im = Image.new("RGB", (W, H), (246, 244, 240))
    d = ImageDraw.Draw(im)
    d.text((12, 8), f"{name}", fill=(20, 20, 20), font=font(26))
    d.text((12, 42), f"{m['beats']} beats @ 123 BPM  |  energy {m['energy']}  |  kind {m['kind']}  |  "
           f"travel {m['travel']} m  |  space {m['space']} m  |  src {m['source']} ({m.get('src_bpm')} BPM)",
           fill=(60, 60, 60), font=font(15))
    d.text((12, 62), m["credit"][:180], fill=(110, 110, 110), font=font(12))
    # timeline
    x0, x1, y0 = 40, W - 40, 88
    def bx(b):
        return x0 + (x1 - x0) * b / beats
    d.line([(x0, y0 + 26), (x1, y0 + 26)], fill=(150, 150, 150))
    for b in range(beats + 1):
        col = (30, 30, 30) if b % 4 == 0 else (150, 150, 150)
        d.line([(bx(b), y0), (bx(b), y0 + 52)], fill=col, width=3 if b % 4 == 0 else 1)
        d.text((bx(b) + 3, y0 - 2), str(b), fill=col, font=font(12))
    for a in m["accents"]:
        d.polygon([(bx(a) - 6, y0 + 12), (bx(a) + 6, y0 + 12), (bx(a), y0 + 24)], fill=(235, 120, 20))
    for i, sd in enumerate("LR"):
        for a, b in m["contacts"][sd]:
            d.rectangle([bx(a), y0 + 30 + i * 10, bx(min(b, beats)), y0 + 37 + i * 10],
                        fill=(200, 60, 60) if sd == "L" else (60, 60, 200))
    d.text((4, y0 + 28), "L", fill=(200, 60, 60), font=font(11))
    d.text((4, y0 + 38), "R", fill=(60, 60, 200), font=font(11))
    y = 170
    d.text((W - 520, 8), "trails: hips (yellow), hand.L (red), hand.R (blue); dots = beats, big = 0/4",
           fill=(90, 90, 90), font=font(13))
    for view in views:
        files = sorted(glob.glob(os.path.join(fdir, f"{view}_*.png")))
        for k, f in enumerate(files):
            r, c = divmod(k, per_row)
            x = c * CW
            yy = y + r * (CH + 18)
            cell = Image.open(f).convert("RGB").resize((CW, CH), Image.LANCZOS)
            im.paste(cell, (x, yy + 18))
            b = k * step
            acc = any(abs(b - a) < 1e-6 for a in m["accents"])
            col = (30, 30, 30) if b % 4 == 0 else (235, 120, 20) if acc else (190, 190, 190)
            d.rectangle([x + 2, yy + 2, x + CW - 2, yy + 14], fill=col)
            hit = b in m.get("hits", []) or b in m.get("pickups", [])
            d.text((x + 6, yy + 1), f"{view} beat {b:g}" + ("  HIT" if b in m.get("hits", []) else "  pickup" if b in m.get("pickups", []) else "  accent" if acc else ""),
                   fill=(255, 255, 255) if col != (190, 190, 190) else (40, 40, 40), font=font(11))
        y += rows * (CH + 18)
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, f"{name}.jpg")
    im.save(p, quality=85)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", default="assets/build/mocap_meta.json")
    ap.add_argument("--frames", default="assets/build/mocap_frames")
    ap.add_argument("--out", default="docs/shots/dance/mocap")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    meta = json.load(open(a.meta))
    only = set(x for x in a.only.split(",") if x)
    for name, m in meta.items():
        if only and name not in only:
            continue
        fd = os.path.join(a.frames, name)
        if os.path.isdir(fd):
            print(sheet(name, m, fd, a.out))


if __name__ == "__main__":
    main()
