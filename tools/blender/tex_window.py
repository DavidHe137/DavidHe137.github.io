#!/usr/bin/env python3
"""Window-wall textures (environment track, window-wall unit): painted warehouse brick, exterior brick, black window
steel and rough-sawn timber for the beams. System python (numpy + Pillow), after `python3 tools/fetch_assets.py`:

    python3 tools/blender/tex_window.py [--only brick,steel,beam]

Writes assets/build/textures/kitchen/window_<name>_{col,nrm,orm}.jpg (glTF ORM packing, OpenGL normals), all seeded.

Brick (docs/facts/environment-window.json): US standard face 8 x 2-1/4 in with ~1/2 in weathered joints, American
common bond (a header course every 6th course). The tile is 6 stretcher pitches x 18 courses = BRICK_TILE metres
square, so geometry must map it with uv size = BRICK_TILE (gen_room.BRICK_UV) for the bricks to be real-size.
Everything is drawn per brick (tone, bulge, chipped arrises, paint thickness), not from a photo, so the bond and the
scale are exact; the painted_plaster_wall scan only adds paint micro-relief.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitchen_textures import (blend_normals, blur, dec, enc, lin2srgb, noise, normal_from_height, orm, ph, resize,  # noqa: E402
                              save)

# ---------------------------------------------------------------- brick layout (tunables)
BRICK_TILE = 1.2768          # m: 6 stretcher pitches (0.2128) = 18 courses (0.0709)
STRETCHERS, COURSES = 6, 18
HEADER_EVERY = 6             # American common bond
JOINT = 0.0125               # m, weathered 1/2 in joints
N = 2048                     # px (0.62 mm / px)


def _brick_fields(rng):
    """Per-pixel brick id, local edge distance (px) and per-brick randoms for the bond."""
    px = BRICK_TILE / N
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    ch = N / COURSES
    course = np.floor(yy / ch).astype(np.int32)
    header = (course % HEADER_EVERY) == 0
    pitch = np.where(header, N / STRETCHERS / 2, N / STRETCHERS)
    off = np.where(header, N / STRETCHERS / 4, np.where(course % 2 == 1, N / STRETCHERS / 2, 0.0))
    xs = xx - off
    idx = np.floor(xs / pitch).astype(np.int32)
    nper = np.where(header, STRETCHERS * 2, STRETCHERS)
    idx = np.mod(idx, nper)
    lx = np.mod(xs, pitch)
    ly = yy - course * ch
    j = JOINT / px / 2
    dx = np.minimum(lx - j, pitch - j - lx)
    dy = np.minimum(ly - j, ch - j - ly)
    d = np.minimum(dx, dy)                                    # >0 inside the brick, <0 in the mortar
    bid = course * 64 + idx + header * 4096
    # per-brick randoms (8 channels) looked up through a table
    table = rng.random((4096 * 2, 8)).astype(np.float32)
    R = table[np.mod(bid, table.shape[0])]
    # per-brick tilt: a linear ramp across the brick for the "hand-laid" unevenness
    u = (lx / pitch - 0.5)
    v = (ly / ch - 0.5)
    return dict(d=d, R=R, u=u, v=v, header=header, course=course, px=px)


def brick(painted=True, name="window_brick"):
    rng = np.random.default_rng(31 if painted else 32)
    F = _brick_fields(rng)
    d, R, u, v = F["d"], F["R"], F["u"], F["v"]
    px = F["px"] * 1000.0                                     # mm per px
    # ---- height (mm): brick body, bulge/tilt per brick, chipped arrises, pitted faces, recessed mortar
    edge_n = noise(N, N, 96, rng, 3) - 0.5
    chip_n = noise(N, N, 40, rng, 4)
    dd = d + edge_n * 1.6 * (0.5 + R[..., 6]) + (noise(N, N, 24, rng, 2) - 0.5) * 3.0 - np.clip(chip_n - 0.66, 0, 1) ** 1.5 * 140.0 * (R[..., 5] > 0.45)
    round_mm = 1.6
    body = np.clip(dd * px / round_mm, 0, 1)
    body = body * body * (3 - 2 * body)                       # smooth rounded arris
    pits = noise(N, N, 256, rng, 2)
    pits = -np.clip(pits - 0.72, 0, 1) * 4.0
    face = 0.0 + (R[..., 0] - 0.5) * 1.6 + (u * (R[..., 1] - 0.5) + v * (R[..., 2] - 0.5)) * 1.5 \
        - (u * u + v * v) * -0.8 + pits + (noise(N, N, 24, rng, 4) - 0.5) * 1.6 + (noise(N, N, 120, rng, 3) - 0.5) * 0.9
    mortar = -6.0 + (noise(N, N, 160, rng, 3) - 0.5) * 2.0 + np.clip(-d * px - 2, 0, 4) * -0.15
    hgt = mortar * (1 - body) + face * body
    # ---- masks
    mort = 1 - body
    if painted:
        loss_big = noise(N, N, 3, rng, 5)
        loss = np.clip((loss_big + (noise(N, N, 90, rng, 3) - 0.5) * 0.08 - 0.80) * 60, 0, 1)            # rare scraped patches
        small = noise(N, N, 22, rng, 4)
        cluster = np.clip((noise(N, N, 7, rng, 4) - 0.55) * 5, 0, 1) * (R[..., 5] > 0.3)
        loss = np.maximum(loss, np.clip((small - 0.84 + 0.06 * cluster) * 40, 0, 1) * cluster)   # flakes, in clusters                          # scraped / flaked patches
        arris = np.clip(1 - dd * px / 5.0, 0, 1) * body                      # paint chips along the brick arrises
        loss = np.maximum(loss, arris * np.clip((noise(N, N, 64, rng, 3) - 0.74) * 6, 0, 1) * (R[..., 4] > 0.6))
        loss = np.maximum(loss, mort * np.clip((noise(N, N, 48, rng, 3) - 0.7) * 5, 0, 1))
        loss *= np.clip(1 + (pits < -0.3) * -1.0, 0, 1)                      # paint survives in the pits
        paint = 1 - loss
    else:
        paint = np.zeros_like(d)
    # ---- colour (linear)
    hue = R[..., 3:4]
    red = np.array([0.30, 0.105, 0.058], np.float32) * (1 - hue) + np.array([0.20, 0.075, 0.052], np.float32) * hue
    red = red * (0.75 + 0.5 * R[..., 4:5])
    orange = (R[..., 6:7] > 0.95) * (np.array([0.40, 0.17, 0.08], np.float32) - red)
    red = red + orange
    speck = noise(N, N, 512, rng, 1)
    red = red * (0.85 + 0.3 * speck[..., None])
    clinker = (R[..., 7:8] > 0.93)                                            # a few dark burnt headers/stretchers
    red = np.where(clinker, red * 0.45, red)
    mortar_col = np.array([0.30, 0.285, 0.255], np.float32) * (0.85 + 0.3 * noise(N, N, 80, rng, 3))[..., None]
    raw = red * body[..., None] + mortar_col * mort[..., None]
    if not painted:  # exterior face: soot-darkened and rain-damp
        raw *= (0.7 + 0.25 * noise(N, N, 6, rng, 4))[..., None]
    # efflorescence: salt bloom on exposed brick, strongest beside the joints
    eff = np.clip((noise(N, N, 10, rng, 5) - 0.55) * 3, 0, 1) * (0.4 + 0.6 * np.clip(1 - dd * px / 8, 0, 1))
    eff *= (1 - paint) * (0.5 if not painted else 1.0)
    if painted:  # scraped areas keep a chalky film of old limewash
        haze = 0.45 + 0.4 * noise(N, N, 14, rng, 4)
        raw = raw * (1 - haze[..., None] * 0.5) + np.array([0.6, 0.58, 0.54], np.float32) * (haze * 0.5)[..., None] * 0.6
    raw = raw * (1 - 0.55 * eff[..., None]) + np.array([0.52, 0.50, 0.46], np.float32) * 0.55 * eff[..., None]
    if painted:
        plaster_n = dec(ph("painted_plaster_wall", "nor_gl"))
        pw = np.array([0.68, 0.655, 0.61], np.float32)
        tone = (0.80 + 0.21 * R[..., 0:1]) * (0.92 + 0.1 * noise(N, N, 5, rng, 5))[..., None]
        thin = np.clip((hgt - 0.6) / 1.5, 0, 1) * R[..., 2] * 0.5 + 0.15 * np.clip(noise(N, N, 20, rng, 3) - 0.5, 0, 1)
        paint_col = pw * tone
        paint_col = paint_col * (1 - thin[..., None] * 0.18) + red * 1.8 * thin[..., None] * 0.18   # brick ghosting through
        paint_col = paint_col * (1 - (mort * (noise(N, N, 300, rng, 2) - 0.5) * 0.35)[..., None])   # sandy joints
        paint_col = paint_col * (1 - (body * (noise(N, N, 60, rng, 3) - 0.5) * 0.12)[..., None])
        paint_col = paint_col * (1 - ((0.22 + 0.2 * noise(N, N, 30, rng, 3)) * mort)[..., None])                                       # older, dirtier paint in joints
        col = paint_col * paint[..., None] + raw * (1 - paint[..., None])
        hgt_p = blur(hgt, 1.6) + 0.25                                          # paint fills pits, adds a film step
        hgt = hgt_p * paint + hgt * (1 - paint)
    else:
        col = raw
    # ---- normal, AO, roughness
    n = normal_from_height(hgt, 1.0 / px * 0.6)
    if painted:
        pn = plaster_n.copy()
        pn[..., :2] *= 0.6 * paint[..., None]
        n = blend_normals(n, pn / np.linalg.norm(pn, axis=-1, keepdims=True))
    cav = blur(hgt, 10) - hgt
    ao = np.clip(1 - np.clip(cav, 0, None) * 0.13, 0.3, 1)
    if painted:
        rgh = 0.70 + 0.08 * (noise(N, N, 16, rng, 3) - 0.5)
        rgh = rgh * paint + (0.88 + 0.06 * mort) * (1 - paint)
    else:
        rgh = 0.78 + 0.1 * mort + 0.08 * (noise(N, N, 16, rng, 3) - 0.5)   # damp
    # recessed joints: the brick above throws a shadow into the bed joint (key light is overhead: pendants/downlights);
    # AO darkens the joint, never the brick face (a dark contour on the face read as "puffy" raised mortar)
    above = np.roll(body, 7, axis=0)                     # image row 0 = top: rolling down = the brick above
    shade = np.clip(above - body, 0, 1) * mort
    shade = blur(shade, 1.5)
    col = col * (1 - 0.55 * shade[..., None])
    col = col * (1 - (1 - ao) * mort * 0.9)[..., None]
    save(f"{name}_col.jpg", lin2srgb(col))
    save(f"{name}_nrm.jpg", enc(n))
    save(f"{name}_orm.jpg", orm(ao, np.clip(rgh, 0.3, 0.98), 0))


def steel():
    """Hot-rolled steel window sections under a century of black paint: satin, orange-peel, built-up repaints,
    a few chips to bright steel with rust halos. 1K tile, mapped at 0.5 m (gen_steel_window.STEEL_UV)."""
    rng = np.random.default_rng(33)
    s = 1024
    peel = noise(s, s, 180, rng, 2)
    layers = noise(s, s, 6, rng, 5)
    sag = resize(rng.random((s // 16, 3)).astype(np.float32), s, s)          # drips run down V
    hgt = peel * 0.25 + layers * 1.2 + sag * 0.4
    chips_n = noise(s, s, 48, rng, 4)
    chip = np.clip((chips_n - 0.93) * 14, 0, 1) * (layers > 0.6)
    rust = np.clip((chips_n - 0.88) * 6, 0, 1) * (layers > 0.55) - chip
    rust = np.clip(rust, 0, 1) * (noise(s, s, 120, rng, 2) > 0.45)
    hgt = hgt - chip * 0.8
    base = np.array([0.011, 0.0115, 0.0125], np.float32) * (0.85 + 0.3 * layers)[..., None]
    rub = np.clip((noise(s, s, (4, 24), rng, 4) - 0.55) * 3, 0, 1)            # rubbed glossier streaks
    col = base * (1 - chip[..., None]) + np.array([0.33, 0.32, 0.31], np.float32) * chip[..., None]
    col = col * (1 - rust[..., None]) + np.array([0.09, 0.035, 0.015], np.float32) * rust[..., None]
    rgh = np.clip(0.40 - 0.10 * rub + 0.06 * (peel - 0.5) + 0.35 * rust - 0.1 * chip, 0.2, 0.9)
    met = chip
    save("window_steel_col.jpg", lin2srgb(col))
    save("window_steel_nrm.jpg", enc(normal_from_height(blur(hgt, 0.8), 2.5)))
    save("window_steel_orm.jpg", orm(np.ones_like(rgh), rgh, met))


def beam():
    """Rough-sawn, 120-year-old yellow-pine/fir timber: band-saw kerf lines across the grain, seasoning checks
    along it, grey-brown patina with soot in the checks. U = along the grain. Mapped at BEAM_UV (1.6 m)."""
    rng = np.random.default_rng(34)
    h = w = 2048
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # straight old-growth grain: annual rings as latewood bands along U, gently wandering (flat-sawn faces)
    warp = noise(w, h, (2, 10), rng, 4) * 40 + noise(w, h, (6, 40), rng, 3) * 6
    sp = rng.uniform(5, 24, 600).astype(np.float32)                       # per-ring widths (px): growth years vary
    edges = np.concatenate([[0], np.cumsum(sp)])
    yw = np.mod(yy + warp, edges[-1])
    k = np.searchsorted(edges, yw, side="right") - 1
    ring = (yw - edges[k]) / sp[np.clip(k, 0, sp.size - 1)]
    ring = ring.astype(np.float32)
    late = np.clip((ring - 0.72) * 6, 0, 1) * np.clip((1.0 - ring) * 12, 0, 1)
    late = np.maximum(late, np.clip((ring - 0.72) * 6, 0, 1) * 0.6)
    ew = np.array([0.20, 0.125, 0.07], np.float32)
    lw = np.array([0.075, 0.045, 0.028], np.float32)
    lin = ew * (1 - late[..., None]) + lw * late[..., None]
    streak = resize(rng.random((96, 3)).astype(np.float32), w, h)
    lin *= (0.8 + 0.4 * streak)[..., None]
    # band-saw kerf marks: slightly slanted near-vertical lines every ~1 cm (px ~ 1.6 m / 2048)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    kerf = np.sin((xx + yy * 0.08 + 40 * noise(w, h, (6, 3), rng, 3)) * 2 * np.pi / 21.0)
    kerf = (0.5 + 0.5 * kerf) ** 4 * np.clip(noise(w, h, (12, 4), rng, 3) * 1.6 - 0.4, 0, 1)
    hgt = kerf * 0.9 + noise(w, h, (64, 512), rng, 3) * 0.8 + streak * 0.5 - late * 0.6
    lin *= (0.93 + 0.12 * kerf)[..., None]
    # seasoning checks: long thin cracks along the grain
    chk = np.zeros((h, w), np.float32)
    for _ in range(42):
        y0 = rng.uniform(0, h)
        x0 = rng.uniform(0, w)
        length = rng.uniform(0.15, 0.6) * w
        wid = rng.uniform(1.0, 3.5)
        t = np.linspace(0, 1, 400)
        ys = y0 + np.cumsum(rng.normal(0, 0.25, t.size))
        xs = x0 + t * length
        for x_, y_ in zip(xs[::2], ys[::2]):
            xi, yi = int(x_) % w, int(y_) % h
            taper = 1.0
            r = int(np.ceil(wid * 2))
            for dy in range(-r, r + 1):
                chk[(yi + dy) % h, xi:xi + 6] = np.maximum(chk[(yi + dy) % h, xi:xi + 6], np.exp(-(dy / wid) ** 2) * taper)
    chk = blur(chk, 0.7)
    hgt = hgt - chk * 6.0
    lin *= (1 - 0.9 * chk)[..., None]
    lin *= 0.72
    soot = noise(w, h, (3, 6), rng, 4)
    lin *= (0.65 + 0.5 * soot)[..., None]
    lin = lin * 0.85 + np.array([0.06, 0.055, 0.05], np.float32) * 0.15        # grey patina
    n = normal_from_height(blur(hgt, 0.8), 1.4)
    rgh = np.clip(0.82 + 0.1 * (noise(w, h, 16, rng, 3) - 0.5) + 0.1 * chk, 0.6, 0.98)
    ao = np.clip(1 - chk * 0.7 - (1 - kerf) * 0.05, 0.2, 1)
    save("window_beam_col.jpg", lin2srgb(lin))
    save("window_beam_nrm.jpg", enc(n))
    save("window_beam_orm.jpg", orm(ao, rgh, 0))


JOBS = {"brick": lambda: brick(True, "window_brick"), "brick_ext": lambda: brick(False, "window_brick_ext"),
        "steel": steel, "beam": beam}

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    for k, f in JOBS.items():
        if only is None or k in only:
            f()
