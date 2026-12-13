"""Flat artwork for the record player: the 7" label and the deck-plate printing.

Runs under the system python3 with Pillow (Blender's bundled Python has no PIL).
music_record_player.py calls it as a subprocess:
    python3 tools/blender/music_lib_art.py --out <dir> --spec '<json>'
Writes <dir>/label.png (RGB, the disc r in [0, R] mapped to the full square, +Y = up/back)
and <dir>/deck_print.png (RGBA ink layer over the deck plate, top of image = back of deck).
All artwork is original (no real record-label marks): an invented "Water Street Records"
imprint with a crescent-moon-and-rat emblem.
"""
import argparse
import json
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = {
    "sans_bold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"],
    "sans": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"],
    "cond": ["/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "serif_bold": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"],
    "script": ["/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"],
}


def font(kind, size):
    for p in FONTS[kind]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def arc_text(img, text, cx, cy, radius, center_deg, fnt, fill, top=True, spacing=1.0):
    """Draw text along a circle. top=True: reads clockwise along the top arc (letter tops outward).
    top=False: reads left-to-right along the bottom arc (letter tops toward the centre).
    center_deg: angle of the text centre, measured clockwise from 12 o'clock."""
    widths = [fnt.getbbox(ch)[2] - fnt.getbbox(ch)[0] if ch != " " else fnt.size * 0.32 for ch in text]
    widths = [w * spacing + fnt.size * 0.06 for w in widths]
    total = sum(widths)
    ang_total = total / radius  # radians
    a = math.radians(center_deg) - (ang_total / 2 if top else -ang_total / 2)
    for ch, w in zip(text, widths):
        da = w / radius
        mid = a + (da / 2 if top else -da / 2)
        if ch.strip():
            s = int(fnt.size * 2.2)
            tile = Image.new("RGBA", (s, s), (0, 0, 0, 0))
            d = ImageDraw.Draw(tile)
            d.text((s / 2, s / 2), ch, font=fnt, fill=fill, anchor="mm")
            rot = -math.degrees(mid) if top else 180 - math.degrees(mid)
            tile = tile.rotate(rot, resample=Image.BICUBIC)
            x = cx + radius * math.sin(mid)
            y = cy - radius * math.cos(mid)
            img.alpha_composite(tile, (int(round(x - s / 2)), int(round(y - s / 2))))
        a += da if top else -da


def emblem(d, cx, cy, s, ink, paper):
    """Crescent moon with a small rat sitting in its bowl, listening (original drawing)."""
    # moon
    d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=ink)
    d.ellipse([cx - s * 0.62, cy - s * 1.18, cx + s * 1.25, cy + s * 0.55], fill=paper)
    # rat body sitting on the inner curve of the crescent
    bx, by = cx - s * 0.05, cy + s * 0.18
    d.ellipse([bx - s * 0.30, by - s * 0.26, bx + s * 0.22, by + s * 0.22], fill=ink)          # body
    d.ellipse([bx + s * 0.06, by - s * 0.48, bx + s * 0.40, by - s * 0.18], fill=ink)          # head
    d.polygon([(bx + s * 0.36, by - s * 0.40), (bx + s * 0.58, by - s * 0.30), (bx + s * 0.36, by - s * 0.24)], fill=ink)  # snout
    d.ellipse([bx + s * 0.04, by - s * 0.66, bx + s * 0.22, by - s * 0.44], fill=ink)          # ear
    d.ellipse([bx + s * 0.08, by - s * 0.62, bx + s * 0.19, by - s * 0.48], fill=paper)        # inner ear
    d.ellipse([bx + s * 0.27, by - s * 0.39, bx + s * 0.32, by - s * 0.34], fill=paper)        # eye
    # tail curling out over the moon tip
    pts = []
    for k in range(40):
        t = k / 39
        a = math.pi * (0.95 + 1.15 * t)
        r = s * (0.55 - 0.25 * t)
        pts.append((bx - s * 0.18 + r * math.cos(a) * 0.9, by + s * 0.05 - r * math.sin(a) * 0.7))
    d.line(pts, fill=ink, width=max(2, int(s * 0.06)), joint="curve")
    # three music notes drifting up-right
    for i, (nx, ny, sc) in enumerate([(0.75, -0.55, 0.22), (1.02, -0.95, 0.18), (0.55, -1.12, 0.15)]):
        x, y = cx + s * nx, cy + s * ny
        r = s * sc * 0.45
        d.ellipse([x - r * 1.25, y - r, x + r * 1.25, y + r], fill=ink)
        d.line([(x + r * 1.1, y), (x + r * 1.1, y - s * sc * 2.2)], fill=ink, width=max(2, int(s * 0.04)))
        d.line([(x + r * 1.1, y - s * sc * 2.2), (x + r * 2.4, y - s * sc * 1.6)], fill=ink, width=max(2, int(s * 0.04)))


def label(path, R=0.045, hole=0.0191, N=1024, seed=7):
    rnd = random.Random(seed)
    px = N / (2 * R)  # pixels per metre
    c = N / 2
    paper = (222, 170, 70, 255)     # mustard
    band = (28, 64, 70, 255)        # deep teal
    ink = (28, 52, 58, 255)
    cream = (240, 226, 196, 255)
    img = Image.new("RGBA", (N, N), band)
    d = ImageDraw.Draw(img)
    r_band = 0.0368 * px
    d.ellipse([c - r_band, c - r_band, c + r_band, c + r_band], fill=paper)
    d.ellipse([c - r_band - 4, c - r_band - 4, c + r_band + 4, c + r_band + 4], outline=cream, width=3)
    d.ellipse([c - r_band + 7, c - r_band + 7, c + r_band - 7, c + r_band - 7], outline=ink, width=2)
    # outer band text
    arc_text(img, "WATER STREET RECORDS", c, c, 0.0410 * px, 0, font("cond", 44), cream, top=True, spacing=1.05)
    arc_text(img, "BROOKLYN  •  HIGH FIDELITY  •  N.Y.", c, c, 0.0410 * px, 180, font("cond", 30), cream, top=False)
    # emblem above the hole
    emblem(d, c - 10, c - 0.0272 * px, 0.0068 * px, ink, paper)
    # side / speed either side of the hole
    d.text((c - 0.0288 * px, c - 6), "SIDE", font=font("sans_bold", 26), fill=ink, anchor="mm")
    d.text((c - 0.0288 * px, c + 26), "A", font=font("serif_bold", 44), fill=ink, anchor="mm")
    d.text((c + 0.0288 * px, c - 6), "45", font=font("serif_bold", 44), fill=ink, anchor="mm")
    d.text((c + 0.0288 * px, c + 30), "RPM", font=font("sans_bold", 24), fill=ink, anchor="mm")
    # title + artist along the bottom
    arc_text(img, "WORLD'S END RHAPSODY", c, c, 0.0300 * px, 180, font("serif_bold", 40), ink, top=False, spacing=1.0)
    arc_text(img, "NUJABES", c, c, 0.0250 * px, 180, font("sans_bold", 28), ink, top=False, spacing=1.25)
    d.text((c + 0.0205 * px, c - 0.0215 * px), "WS-451", font=font("sans", 20), fill=ink, anchor="mm")
    # hole ring printing
    rh = hole * px
    d.ellipse([c - rh - 16, c - rh - 16, c + rh + 16, c + rh + 16], outline=ink, width=2)
    # ageing: spindle wear ring, scuffs, ink density mottling, slight blur
    wear = Image.new("L", (N, N), 0)
    wd = ImageDraw.Draw(wear)
    for k in range(260):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rh + rnd.uniform(4, 34)
        l = rnd.uniform(0.1, 0.6)
        pts = [(c + r0 * math.cos(a + t * l), c + r0 * math.sin(a + t * l)) for t in (0, 0.25, 0.5, 0.75, 1)]
        wd.line(pts, fill=rnd.randint(40, 120), width=rnd.randint(1, 3))
    for k in range(90):
        x, y = rnd.uniform(0, N), rnd.uniform(0, N)
        a = rnd.uniform(0, math.pi)
        l = rnd.uniform(8, 60)
        wd.line([(x, y), (x + l * math.cos(a), y + l * math.sin(a))], fill=rnd.randint(20, 70), width=1)
    wear = wear.filter(ImageFilter.GaussianBlur(0.8))
    grime = Image.new("RGBA", (N, N), (70, 50, 30, 255))
    img = Image.composite(grime, img, wear.point(lambda v: int(v * 0.55)))
    noise = Image.effect_noise((N, N), 18).filter(ImageFilter.GaussianBlur(1.2))
    img = Image.composite(img, Image.new("RGBA", (N, N), (255, 245, 220, 255)), noise.point(lambda v: 255 - int(max(0, v - 128) * 0.25)))
    img = img.filter(ImageFilter.GaussianBlur(0.45))
    img.convert("RGB").save(path)


def deck_print(path, spec, N=1400):
    Wp, Dp = spec["plate_w"], spec["plate_d"]
    H = int(round(N * Dp / Wp))
    px = N / Wp
    img = Image.new("RGBA", (N, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink = (96, 32, 30, 255)
    gold = (150, 110, 40, 255)

    def P(x, y):  # prop-local (x right, y back) -> pixel
        return ((x + Wp / 2) * px, (Dp / 2 - y) * px)

    # speed knob scale
    kx, ky = P(*spec["speed_knob"])
    rk = spec["knob_r"] * px
    marks = [("16", -150), ("33", -118), ("45", -86), ("78", -54)]   # visible front-left arc
    for txt, a in marks:
        ar = math.radians(a)
        x, y = kx + (rk + 0.0085 * px) * math.sin(ar), ky - (rk + 0.0085 * px) * math.cos(ar)
        d.text((x, y), txt, font=font("sans_bold", int(0.0056 * px)), fill=ink, anchor="mm")
        x0, y0 = kx + (rk + 0.0025 * px) * math.sin(ar), ky - (rk + 0.0025 * px) * math.cos(ar)
        x1, y1 = kx + (rk + 0.0048 * px) * math.sin(ar), ky - (rk + 0.0048 * px) * math.cos(ar)
        d.line([(x0, y0), (x1, y1)], fill=ink, width=3)
    d.text((kx + rk + 0.0075 * px, ky + 0.0060 * px), "RPM", font=font("sans_bold", int(0.0030 * px)), fill=ink, anchor="mm")
    # volume knob: OFF + rising wedge
    vx, vy = P(*spec["volume_knob"])
    d.text((vx - rk - 0.0085 * px, vy + 0.006 * px), "OFF", font=font("sans_bold", int(0.0042 * px)), fill=ink, anchor="mm")
    pts_o, pts_i = [], []
    for k in range(41):
        a = math.radians(-120 + 240 * k / 40)
        w = 0.0004 + 0.0020 * k / 40
        r0 = rk + 0.0028 * px
        pts_i.append((vx + r0 * math.sin(a), vy - r0 * math.cos(a)))
        pts_o.append((vx + (r0 + w * px) * math.sin(a), vy - (r0 + w * px) * math.cos(a)))
    d.polygon(pts_i + pts_o[::-1], fill=ink)
    d.text((vx, vy - rk - 0.0080 * px), "VOLUME", font=font("sans_bold", int(0.0042 * px)), fill=ink, anchor="mm")
    # pilot lamp bezel ring label
    lx, ly = P(*spec["lamp"])
    d.text((lx, ly - 0.0072 * px), "ON", font=font("sans_bold", int(0.0030 * px)), fill=ink, anchor="mm")
    # maker's mark, front centre (original)
    mx, my = P(spec["mark"][0], spec["mark"][1])
    d.text((mx, my), "Water Street", font=font("script", int(0.0068 * px)), fill=gold, anchor="mm")
    d.text((mx, my + 0.0072 * px), "MODEL WS-45", font=font("sans_bold", int(0.0026 * px)), fill=ink, anchor="mm")
    # arm rest legend + cue arrows
    cx_, cy_ = P(*spec["cue"])
    d.text((cx_ - 0.0002 * px, cy_ - 0.0105 * px), "CUE", font=font("sans_bold", int(0.0028 * px)), fill=ink, anchor="mm")
    # pin-stripe border inset
    b = 0.0042 * px
    d.rounded_rectangle([b, b, N - b, H - b], radius=0.010 * px, outline=gold, width=3)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img.save(path)


def sticker(path, W=512, H=300, seed=3):
    """Second-hand shop price sticker (original)."""
    rnd = random.Random(seed)
    img = Image.new("RGB", (W, H), (226, 210, 168))
    d = ImageDraw.Draw(img)
    red = (150, 34, 28)
    d.rounded_rectangle([10, 10, W - 10, H - 10], radius=26, outline=red, width=7)
    d.text((W / 2, 62), "WATER ST. MUSIC", font=font("cond", 42), fill=red, anchor="mm")
    d.line([(40, 104), (W - 40, 104)], fill=red, width=3)
    d.text((W / 2, 160), "$19.95", font=font("serif_bold", 78), fill=(40, 30, 26), anchor="mm")
    d.text((W / 2, 238), "GUARANTEED  •  BROOKLYN", font=font("sans_bold", 26), fill=red, anchor="mm")
    # handwritten pencil tick + grime + fading
    d.line([(400, 150), (415, 172), (452, 122)], fill=(70, 70, 80), width=5)
    for _ in range(400):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        d.point((x, y), fill=(200, 188, 160))
    img = img.filter(ImageFilter.GaussianBlur(0.7))
    grime = Image.radial_gradient("L").resize((W, H)).point(lambda v: int(v * 0.55))
    img = Image.composite(Image.new("RGB", (W, H), (170, 150, 110)), img, grime)
    img.save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--spec", required=True)
    a = ap.parse_args()
    spec = json.loads(a.spec)
    os.makedirs(a.out, exist_ok=True)
    label(os.path.join(a.out, "label.png"), R=spec["label_r"], hole=spec["hole_r"])
    deck_print(os.path.join(a.out, "deck_print.png"), spec)
    sticker(os.path.join(a.out, "sticker.png"))
    print("art ok", a.out)
