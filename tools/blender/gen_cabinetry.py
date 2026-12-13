"""Parametric cabinetry generators (environment track, SPEC §13): shaker door and drawer fronts, a cabinet run,
a strip-laminated butcher-block top, open shelves with brass brackets and a picture ledge. glTF-space metres.

Fronts are five-piece shaker frames built as one mesh per front: stiles run full height (vertical grain), rails
butt between them (horizontal grain), a small ovolo-and-quirk sticking profile runs round the opening (it meets
itself in a mitre at the corners, as a coped joint reads), and a flat panel sits 15 mm back. Every piece gets its
own grain direction and texture offset. Tunables are in FRONT / HW below, and a cabinet unit in
content/scene/kitchen.json may override them (e.g. "split": drawer heights as fractions, top to bottom).
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix

import kitchen_lib as K
from kitchen_lib import B, box, lathe, tube

# ------------------------------------------------------------------------------------------ tunables (§21)
FRONT = dict(
    t=0.020,            # front thickness (3/4 in stock)
    frame=0.064,        # stile/rail width (2-1/2 in)
    frame_drawer=0.046, # narrower frame on every drawer front
    slab_below=0.15,   # drawer fronts lower than this are slabs (edge-profiled, no frame)
    edge=0.0028,        # outer edge round-over radius
    recess=0.010,       # depth from the frame face to the panel face
    top_drawer=0.165,   # height of every top drawer band, so the drawer line runs level along the run
    split3=(0.22, 0.33, 0.45),  # graduated 3-drawer stack, top to bottom (fractions of the opening)
    walnut_size=1.8,    # metres per walnut texture tile
)
# ovolo (r 4 mm) + 1 mm quirk + wall down to the panel: (inset from the frame face edge, depth below the face)
STICK = [(0.0, 0.0), (0.0006, 0.0002), (0.001, 0.0006), (0.0025, 0.0021), (0.0029, 0.0027), (0.003, None)]
# small 2 mm eased chamfer, then a square shoulder straight down to the panel: the rail/stile throws a clear shadow line
HW = dict(bar_short=0.160, bar_long=0.224, bar_wide_from=0.5, bar_proj=0.034, bar_r=0.006, bar_over=0.022, door_bar=0.128,
          knob_from_top=0.075, vbar=0.192)

# hero counter: oiled maple reads with a faint satin film at grazing angles (overrides kitchen_build's definition)
K.define("butcher_block", col="butcher_col.jpg", orm="butcher_orm.jpg", nrm="butcher_nrm.jpg", spec=0.4)
K.define("carcass", base=(0.030, 0.022, 0.017, 1), rough=0.75)  # cabinet box: dark, so reveals read as crisp lines
K.define("brass_handled", col="brass_handled_col.jpg", orm="brass_handled_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.15, ao=False, aniso=0.5)
# open shelves / ledge sit in strong pendant + LED light: a darker tint keeps them reading as the same walnut as the fronts
K.define("walnut_shelf", col="walnut_col.jpg", orm="walnut_orm.jpg", nrm="walnut_nrm.jpg", ao=False, tint=(0.50, 0.44, 0.42, 1))
K.define("walnut_end", col="walnut_end_col.jpg", orm="walnut_end_orm.jpg", nrm="walnut_end_nrm.jpg", ao=False)
WALNUT = dict(size=FRONT["walnut_size"])
_rnd = random.Random(7)


def rot_x_to_z():
    """Lathe axis is glTF +Y; turn it to point along glTF +Z (out of a front face)."""
    return Matrix.Rotation(math.radians(90), 4, "X")


def place(o, x, y, z, rot=None):
    if rot is not None:
        o.data.transform(rot)
    o.data.transform(Matrix.Translation(B(x, y, z)))
    return o


def set_uv(o, fn):
    """UV0 from a function of the glTF-space vertex position."""
    me = o.data
    uvl = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for li, lp in enumerate(me.loops):
        co = me.vertices[lp.vertex_index].co
        uvl.data[li].uv = fn(co.x, co.z, -co.y)


# ------------------------------------------------------------------------------------------ hardware
# brass_handled texture: u = 0 deep patina (crevices, posts) ... 1 = polished by hands; v = variation
def bar_pull(name, cx, cy, zf, length, G):
    """Unlacquered brass bar pull: two turned posts and a 12.6 mm bar standing 32 mm proud. The middle of the bar
    is hand-polished, the ends and posts carry patina (UV-driven, brass_handled)."""
    p, r, ov = HW["bar_proj"], HW["bar_r"], HW["bar_over"]
    v0 = _rnd.random()
    half = length / 2 + ov
    for s in (-1, 1):
        o = lathe(f"{name}_post{s}", [(0.0, 0.0), (0.0068, 0.0), (0.0068, 0.0015), (0.0058, 0.003), (0.0042, 0.007),
                                     (0.0068, p - 0.010), (0.0068, p - 0.001), (0.0, p)], "brass_handled", G, segs=20)
        place(o, cx + s * length / 2, cy, zf, rot_x_to_z())
        set_uv(o, lambda x, y, z: (0.05 + 0.25 * (z - zf) / p, v0 + 0.1 * s))
    o = tube(f"{name}_bar", [(cx - half + 0.002 + i * (2 * half - 0.004) / 24, cy, zf + p) for i in range(25)], r, "brass_handled", G, segs=20, caps=False)
    set_uv(o, lambda x, y, z: (max(0.0, 1.0 - abs(x - cx) / half) ** 0.6 * 0.95, v0 + (y - cy) * 3))
    for s in (-1, 1):  # domed ends
        o = lathe(f"{name}_end{s}", [(r, 0.0), (r * 0.92, 0.0012), (r * 0.7, 0.0025), (0.0, 0.0034)], "brass_handled", G, segs=20)
        place(o, cx + s * (half - 0.002), cy, zf + p, Matrix.Rotation(math.radians(-90 * s), 4, "Y"))
        set_uv(o, lambda x, y, z: (0.45, v0))


def vbar_pull(name, cx, cy, zf, length, G):
    p, r, ov = HW["bar_proj"], HW["bar_r"], HW["bar_over"]
    v0 = _rnd.random()
    half = length / 2 + ov
    for s in (-1, 1):
        o = lathe(f"{name}_vpost{s}", [(0.0, 0.0), (0.0068, 0.0), (0.0068, 0.0015), (0.0058, 0.003), (0.0042, 0.007),
                                      (0.0068, p - 0.010), (0.0068, p - 0.001), (0.0, p)], "brass_handled", G, segs=20)
        place(o, cx, cy + s * length / 2, zf, rot_x_to_z())
        set_uv(o, lambda x, y, z: (0.05 + 0.25 * (z - zf) / p, v0))
    o = tube(f"{name}_vbar", [(cx, cy - half + i * 2 * half / 24, zf + p) for i in range(25)], r, "brass_handled", G, segs=20)
    set_uv(o, lambda x, y, z: (max(0.0, 1.0 - abs(y - cy - 0.02) / half) ** 0.6 * 0.95, v0 + (x - cx) * 3))


def knob(name, cx, cy, zf, G):
    """Turned brass mushroom knob: the face is rubbed bright, the neck and rose stay dark."""
    prof = [(0.0, 0.0), (0.0105, 0.0), (0.0105, 0.0016), (0.0085, 0.003), (0.0062, 0.007), (0.0056, 0.014), (0.0075, 0.019),
            (0.0118, 0.024), (0.0152, 0.0285), (0.0160, 0.031), (0.0156, 0.0335), (0.0138, 0.0362), (0.0095, 0.0382), (0.0, 0.0392)]
    o = place(lathe(f"{name}_knob", prof, "brass_handled", G, segs=40), cx, cy, zf, rot_x_to_z())
    v0 = _rnd.random()
    set_uv(o, lambda x, y, z: (min(0.97, 0.05 + 0.9 * max(0.0, (z - zf) - 0.012) / 0.027 * (1.0 - 0.4 * min(1.0, math.hypot(x - cx, y - cy) / 0.016))), v0))


# ------------------------------------------------------------------------------------------ fronts
def frame_panel(name, u0, u1, v0, v1, G, to_world, panel_grain="v", fw=None, t=None, mat="walnut", fwr=None):
    """Five-piece shaker front in a local frame (u right, v up, w out of the face; face plane w = 0, back w = -t).
    to_world(u, v, w) -> glTF xyz must be right-handed (u x v = w). One mesh: outer round-over and side walls,
    butt-jointed frame faces, mitred sticking profile, recessed panel. Per-piece grain via UV."""
    t = t or FRONT["t"]
    e, rec = FRONT["edge"], FRONT["recess"]
    fw = fw or FRONT["frame"]
    s = STICK[-2][0]
    fwr = fwr or fw                             # rail width (drawers: narrower rails, stiles stay aligned with the doors)
    sl, sr = u0 + fw - s, u1 - fw + s          # inner edge of the flat frame face
    vi0, vi1 = v0 + fwr - s, v1 - fwr + s
    bm = bmesh.new()
    cache, tags = {}, []

    def V(u, v, w):
        k = (round(u, 6), round(v, 6), round(w, 6))
        if k not in cache:
            cache[k] = bm.verts.new(B(*to_world(u, v, w)))
        return cache[k]

    def F(vs, tag):
        bm.faces.new(vs)
        tags.append(tag)

    # outer rings: back edge -> round-over -> face; 8 verts (corners + the stile lines on bottom and top)
    rings = [(0.0, -t), (0.0, -e)] + [(e * (1 - math.cos(a)), -e + e * math.sin(a)) for a in [j * math.pi / 8 for j in range(1, 5)]]
    def oring(ins, w):
        a, b, c, d = u0 + ins, u1 - ins, v0 + ins, v1 - ins
        return [V(a, c, w), V(sl, c, w), V(sr, c, w), V(b, c, w), V(b, d, w), V(sr, d, w), V(sl, d, w), V(a, d, w)]
    side_tag = ["sl_end", "rb", "sr_end", "sr", "sr_end", "rt", "sl_end", "sl"]
    R = [oring(i, w) for i, w in rings]
    for ra, rb in zip(R, R[1:]):
        for i in range(8):
            F([ra[i], ra[(i + 1) % 8], rb[(i + 1) % 8], rb[i]], side_tag[i])
    u0e, u1e, v0e, v1e = u0 + e, u1 - e, v0 + e, v1 - e
    F([V(u0e, v0e, 0), V(sl, v0e, 0), V(sl, vi0, 0), V(sl, vi1, 0), V(sl, v1e, 0), V(u0e, v1e, 0)], "sl")
    F([V(sl, v0e, 0), V(sr, v0e, 0), V(sr, vi0, 0), V(sl, vi0, 0)], "rb")
    F([V(sr, v0e, 0), V(u1e, v0e, 0), V(u1e, v1e, 0), V(sr, v1e, 0), V(sr, vi1, 0), V(sr, vi0, 0)], "sr")
    F([V(sl, vi1, 0), V(sr, vi1, 0), V(sr, v1e, 0), V(sl, v1e, 0)], "rt")
    # sticking: rings shrinking from the frame-face edge to the opening and down to the panel
    prof = [(p, d if d is not None else rec + 0.0006) for p, d in STICK]
    S_ = [[V(sl + p, vi0 + p, -d), V(sr - p, vi0 + p, -d), V(sr - p, vi1 - p, -d), V(sl + p, vi1 - p, -d)] for p, d in prof]
    for ra, rb in zip(S_, S_[1:]):
        for i, tg in enumerate(("rb", "sr", "rt", "sl")):
            F([ra[i], ra[(i + 1) % 4], rb[(i + 1) % 4], rb[i]], tg)
    pv = [V(sl + s - 0.0015, vi0 + s - 0.0015, -rec), V(sr - s + 0.0015, vi0 + s - 0.0015, -rec),
          V(sr - s + 0.0015, vi1 - s + 0.0015, -rec), V(sl + s - 0.0015, vi1 - s + 0.0015, -rec)]
    F(pv, "panel")
    o = K.obj_from_bm(name, bm, [mat], G, smooth_angle=38)
    # UVs: grain along u (rails, horizontal panel) or v (stiles, vertical panel); end grain on the stile ends
    grain = {"sl": "v", "sr": "v", "sl_end": "end", "sr_end": "end", "rb": "u", "rt": "u", "panel": panel_grain}
    offs = {k: (_rnd.random() * 1.8, _rnd.random() * 1.8) for k in grain}
    flip = {k: _rnd.choice((-1, 1)) for k in grain}
    me = o.data
    uvl = me.uv_layers.new(name="UVMap")
    loc = list(cache.keys())   # bmesh -> mesh keeps vertex creation order (= cache insertion order)
    sz = FRONT["walnut_size"]
    for p, tg in zip(me.polygons, tags):
        g = grain[tg]
        ou, ov = offs[tg]
        for li in p.loop_indices:
            u, v, w = loc[me.loops[li].vertex_index]
            fl = flip[tg]
            if g == "u":
                uv = (fl * u / sz + ou, (v + w) / sz + ov)
            elif g == "v":
                uv = (fl * v / sz + ou, (u + w) / sz + ov)
            else:
                uv = (u * 4 + ou, w * 4 + ov)
            uvl.data[li].uv = uv
    return o


def slab(name, u0, u1, v0, v1, G, to_world, t=None, mat="walnut"):
    """Edge-profiled slab (shallow drawer fronts): horizontal grain, rounded edges."""
    t = t or FRONT["t"]
    pts = [to_world(u0, v0, -t), to_world(u1, v1, 0)]
    xs, ys, zs = zip(*pts)
    return box(name, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), mat, G, bevel=FRONT["edge"], segs=3,
               uv=dict(size=FRONT["walnut_size"], grain="x"), cull="-z")


def shaker_front(name, x0, x1, y0, y1, G, kind="door", pull="bar", zf=-0.02, hinge="l"):
    """A door or drawer front on the run's face plane z = zf, with its hardware."""
    w, h = x1 - x0, y1 - y0
    tw = lambda u, v, ww: (u, v, zf + ww)  # noqa: E731
    if kind == "drawer" and h < FRONT["slab_below"]:
        slab(name, x0, x1, y0, y1, G, tw)
        fw = 0.0
    else:
        fw = min(FRONT["frame"], w * 0.2)
        fwr = FRONT["frame_drawer"] if kind == "drawer" else fw
        frame_panel(name, x0, x1, y0, y1, G, tw, panel_grain="u" if kind == "drawer" else "v", fw=fw, fwr=fwr)
    if pull == "bar":
        L = HW["bar_long"] if w >= HW["bar_wide_from"] else HW["bar_short"]
        cy = (y0 + y1) / 2 if kind == "drawer" else y1 - max(fw, 0.06) / 2 - 0.004
        bar_pull(f"{name}_pull", (x0 + x1) / 2, cy, zf, L, G)
    elif pull == "knob":   # one hardware language along the run: short vertical bars on door stiles
        cx = x1 - fw / 2 if hinge == "l" else x0 + fw / 2
        vbar_pull(name, cx, y1 - 0.05 - HW["door_bar"] / 2, zf, HW["door_bar"], G)
    elif pull == "vbar":
        cx = x1 - fw / 2 if hinge == "l" else x0 + fw / 2
        vbar_pull(name, cx, y1 - 0.05 - HW["vbar"] / 2, zf, HW["vbar"], G)


def drawer_stack(nm, a, b, y0, y1, g, G, zf, split):
    """Graduated drawers (fractions top->bottom); the top drawer is pinned to FRONT.top_drawer so the drawer line
    runs level across neighbouring units."""
    H = y1 - y0
    top = FRONT["top_drawer"]
    rest = [f / sum(split[1:]) * (H - top) for f in split[1:]]
    hs = [top] + rest
    yy = y1
    for k, hh in enumerate(hs):
        lo = max(y0, yy - hh)
        shaker_front(f"{nm}_d{k}", a, b, lo + (g / 2 if k < len(hs) - 1 else 0), yy - (g / 2 if k else 0), G, "drawer", "bar", zf)
        yy -= hh


def cabinet_run(spec, counter, G="cabinets"):
    zf = spec["face_z"]
    g = spec["reveal"]
    y_top = counter["y"] - counter["thickness"]
    y0, y1 = spec["toe"] + g, y_top - g
    wall_z = counter["z0"]
    rx0, rx1 = counter["range_gap"]
    t = FRONT["t"]
    x_run0 = spec["units"][0]["x0"]   # the counter may overhang the end panel (counter x0 < run start)
    for seg in ((x_run0, rx0 - 0.005), (rx1 + 0.005, counter["x1"])):
        a, b = seg
        box(f"carcass_{a:.2f}", a, b, spec["toe"], y_top, wall_z, zf - t, "carcass", G, bevel=0.0, cull="-z,+y,-y")
        box(f"toe_{a:.2f}", a + 0.004, b - 0.004, 0.0, spec["toe"] + 0.002, wall_z + 0.02, zf - 0.075, "walnut", G, bevel=0.0015, cull="-z,-y,+y",
            uv=dict(size=FRONT["walnut_size"], grain="x"))
    top = FRONT["top_drawer"]
    for i, u in enumerate(spec["units"]):
        a, b, typ = u["x0"] + g / 2, u["x1"] - g / 2, u["type"]
        nm = f"cab{i}"
        if typ == "doors2":
            m = (a + b) / 2
            shaker_front(f"{nm}_l", a, m - g / 2, y0, y1, G, "door", "knob", zf, hinge="l")
            shaker_front(f"{nm}_r", m + g / 2, b, y0, y1, G, "door", "knob", zf, hinge="r")
        elif typ == "panel":   # panel-ready dishwasher: false top drawer + door, one pull on the drawer band
            shaker_front(f"{nm}_d", a, b, y1 - top + g / 2, y1, G, "drawer", "bar", zf)
            shaker_front(f"{nm}_door", a, b, y0, y1 - top - g / 2, G, "door", "none", zf)
        elif typ in ("drawers3", "drawers"):
            drawer_stack(nm, a, b, y0, y1, g, G, zf, u.get("split", FRONT["split3"]))
        elif typ == "door_drawer":
            shaker_front(f"{nm}_d", a, b, y1 - top + g / 2, y1, G, "drawer", "bar", zf)
            shaker_front(f"{nm}_door", a, b, y0, y1 - top - g / 2, G, "door", "knob", zf, hinge=u.get("hinge", "r"))
        elif typ == "pullout":
            shaker_front(nm, a, b, y0, y1, G, "door", "vbar", zf, hinge="r")
    end_panel(spec["end_panel_x"] + spec.get("end_panel_inset", 0.0), wall_z, zf, y_top, spec["toe"], G)


def end_panel(x, z0, z1, y1, toe, G):
    """Finished walnut end panel (left end of the run): a shaker frame-and-panel facing -x, flush with the fronts,
    running down to the floor with a scribed toe."""
    t = 0.020
    frame_panel("end_panel", z0 + 0.004, z1, toe, y1, G, lambda u, v, w: (x - t - w, v, u), panel_grain="v", fw=0.07, t=t)
    # recessed side plinth (the toe kick returns round the end)
    box("end_toe", x - t + 0.0, x + 0.02, 0.0, toe + 0.002, z0 + 0.004, z1 - 0.075, "walnut", G, bevel=0.0015, cull="-y,+y",
        uv=dict(size=FRONT["walnut_size"], grain="z"))


# ------------------------------------------------------------------------------------------ counter
def butcher_block_top(c, sink=None, G="counter"):
    y0, y1 = c["y"] - c["thickness"], c["y"]
    rx0, rx1 = c["range_gap"]
    zb = c.get("back_z", c["z0"])   # scribe the top back to the wall (tucks under the backsplash tile); UVs stay anchored to z0
    for nm, x0, x1 in (("counter_l", c["x0"], rx0 - 0.003), ("counter_r", rx1 + 0.003, c["x1"])):
        bm = K.box_bm(x0, x1, y0, y1, zb, c["z1"])
        o = K.obj_from_bm(nm, bm, ["butcher_block", "butcher_end"], G)
        for p in o.data.polygons:
            p.use_smooth = True
        me = o.data
        bw = me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
        for e in me.edges:
            a, b = me.vertices[e.vertices[0]].co, me.vertices[e.vertices[1]].co
            front = abs(-a.y - c["z1"]) < 1e-5 and abs(-b.y - c["z1"]) < 1e-5
            top = abs(a.z - y1) < 1e-5 and abs(b.z - y1) < 1e-5
            bw.data[e.index].value = 1.0 if (front and top) else 0.0
        if sink and x0 < sink["x0"] < x1:
            import gen_sink
            cut = gen_sink.counter_cutter(sink, y0, y1)   # rounded to the bowl corners + positive reveal
            K.PARTS.remove(cut)
            m = o.modifiers.new("cut", "BOOLEAN")
            m.object = cut
            m.solver = "EXACT"
            K.apply_mods(o)
            bpy.data.objects.remove(cut)
            gen_sink.ease_cut_edge(o, sink, y1)   # 3 mm roundover on the cut-out arris
        K.bevel_obj(o, c["nosing_radius"], 6, weight=True)
        K.bevel_obj(o, 0.0015, 2, angle=35)
        K.apply_mods(o)
        K.cull_faces(o, "-y,-z", (x0, x1, y0, y1, zb, c["z1"]))
        # the right-hand piece (beside the range) mirrors the atlas so its range-side edge gets the range-side wear
        sc = BB_LEN / (rx0 - c["x0"])   # left piece fills the atlas exactly; the right piece mirrors its range end
        counter_uv(o, c, xmap=(lambda x: (x - c["x0"]) * sc) if nm == "counter_l" else (lambda x: BB_LEN - (x - rx1)))
        if sink and x0 < sink["x0"] < x1:
            import gen_sink
            gen_sink.tint_cut_faces(o, sink)


BB_LEN, BB_DEPTH = 3.05, 0.70   # metres covered by the butcher-block atlas (kitchen_textures.py must agree)


def counter_uv(o, c, xmap):
    """u along x (BB_LEN per atlas); v follows the profile from the back edge over the rounded nosing and down the
    front face, so the front strip wraps the edge continuously. End faces get the end-grain material (index 1)."""
    me = o.data
    uvl = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    y1, r, T = c["y"], c["nosing_radius"], c["thickness"]
    depth = c["z1"] - c["z0"]
    for p in me.polygons:
        n = p.normal
        end = abs(n.x) > 0.7
        p.material_index = 1 if end else 0
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            x, y, z = co.x, co.z, -co.y
            if end:
                uvl.data[li].uv = (max(z - c["z0"], 0.0) / BB_DEPTH, (y - (y1 - T)) / T)
                continue
            if z <= c["z1"] - r and n.z > 0.5:
                d = max(z - c["z0"], 0.0)       # the scribed strip behind z0 holds the back grime line
            elif y >= y1 - r and z > c["z1"] - r - 1e-4:  # on the round
                a = math.atan2(z - (c["z1"] - r), y - (y1 - r))
                d = depth - r + max(a, 0) * r
            elif z > c["z1"] - 1e-3:                     # front face
                d = depth - r + math.pi / 2 * r + (y1 - r - y)
            else:                                        # sink cut-out walls: keep the local top position
                d = max(z - c["z0"], 0.0)
            uvl.data[li].uv = (xmap(x) / BB_LEN, 1.0 - d / BB_DEPTH)


# ------------------------------------------------------------------------------------------ shelves
def walnut_board(name, x0, x1, y0, y1, z0, z1, G, bevel=0.003, segs=3, cull="-z"):
    """Walnut board with long grain along x and real end grain (walnut_end) on the x ends."""
    o = box(name, x0, x1, y0, y1, z0, z1, "walnut_shelf", G, bevel=bevel, segs=segs, uv=dict(size=FRONT["walnut_size"], grain="x"), cull=cull)
    o.data.materials.append(K.mat("walnut_end"))
    uvl = o.data.uv_layers["UVMap"]
    for p in o.data.polygons:
        if abs(p.normal.x) > 0.8:
            p.material_index = 1
            for li in p.loop_indices:
                co = o.data.vertices[o.data.loops[li].vertex_index].co
                uvl.data[li].uv = ((-co.y - z0) / 0.3, (co.z - y0) / 0.3)
    return o


def shelf_bracket(name, x, y_under, wall_z, arm, G, leg=0.15, wdt=0.025, t=0.006):
    """Brass shelf bracket: 25 x 5 mm flat-bar L screwed to the brick, with a 6 mm rod gusset on a quarter arc."""
    box(f"{name}_leg", x - wdt / 2, x + wdt / 2, y_under - leg, y_under, wall_z, wall_z + t, "brass_handled", G, bevel=0.0012, segs=2, cull="-z")
    box(f"{name}_arm", x - wdt / 2, x + wdt / 2, y_under - t, y_under, wall_z, wall_z + arm, "brass_handled", G, bevel=0.0012, segs=2, cull="-z")
    rr = min(leg, arm) - 0.03
    tube(f"{name}_gusset", [(x, y_under - t - rr * math.cos(a), wall_z + t + rr * math.sin(a)) for a in [i * math.pi / 2 / 14 for i in range(15)]],
         0.003, "brass_handled", G, segs=12)
    for sy in (y_under - leg + 0.6 * wdt + 0.01, y_under - min(0.04, leg * 0.45)):   # screw heads
        o = lathe(f"{name}_screw{sy:.3f}", [(0.0, 0.0), (0.0042, 0.0), (0.0040, 0.0012), (0.0025, 0.0022), (0.0, 0.0026)], "brass_handled", G, segs=12)
        place(o, x, sy, wall_z + t, rot_x_to_z())
    for o in [q for q in K.PARTS if q.name.startswith(name)]:
        set_uv(o, lambda x_, y_, z_: (0.32 + 0.1 * math.sin(y_ * 40), 0.37))


def open_shelf(s, wall_z, i, G="cabinets"):
    t = s.get("thickness", 0.045)
    walnut_board(f"shelf{i}", s["x0"], s["x1"], s["top"] - t, s["top"], wall_z, wall_z + s["depth"], G, bevel=0.004, segs=4)
    if s.get("brackets", True):
        inset = s.get("bracket_inset", 0.11)
        for k, bx in enumerate((s["x0"] + inset, s["x1"] - inset)):
            shelf_bracket(f"shelf{i}_br{k}", bx, s["top"] - t, wall_z, s["depth"] * 0.75, G)
    if s.get("led"):
        a, b = s["x0"] + 0.02, s["x1"] - 0.02
        y = s["top"] - t
        zc = wall_z + s["depth"] - 0.05      # routed 16 mm channel set 4 cm back from the front: diffuser sits 2 mm up inside it
        box(f"shelf{i}_led_chan", a, b, y - 0.0005, y + 0.012, zc - 0.008, zc + 0.008, "aluminium", G, bevel=0.001, cull="-y")
        box(f"shelf{i}_led_diff", a + 0.002, b - 0.002, y + 0.0015, y + 0.002, zc - 0.006, zc + 0.006, "EMIT_led", "emissive", bevel=0)


def picture_ledge(L, wall_z, G="cabinets"):
    """Walnut picture ledge (SPEC §15): a shallow tray at the back holds the propped prints (bottoms sit 4 mm down,
    so they cannot slide), and the front is a flat walkable strip for rats with a softly rounded nosing."""
    y = L["top"]
    th = L.get("thickness", 0.022)
    z0, z1 = wall_z + 0.002, wall_z + L["depth"]
    back_w = 0.010
    tray = L.get("tray", min(0.048, L["depth"] - 0.06))
    zt0, zt1 = z0 + back_w, z0 + back_w + tray
    walnut_board("ledge_back", L["x0"], L["x1"], y - th, y, z0, zt0, G, bevel=0.0015, segs=2)
    walnut_board("ledge_tray", L["x0"], L["x1"], y - th, y - 0.004, zt0 - 0.001, zt1 + 0.001, G, bevel=0.0, cull="-z,+z")
    walnut_board("ledge_front", L["x0"], L["x1"], y - th, y, zt1, z1, G, bevel=0.0045, segs=4)
    lip = L.get("lip", 0.016)   # low rounded lip: reads as a picture ledge, rats step over it
    if lip:
        walnut_board("ledge_lip", L["x0"], L["x1"], y - 0.002, y + lip, z1 - 0.012, z1, G, bevel=0.004, segs=4)
    for k, bx in enumerate((L["x0"] + 0.09, L["x1"] - 0.09)):   # small brass brackets: the ledge visibly hangs on the brick
        shelf_bracket(f"ledge_br{k}", bx, y - th, wall_z, L["depth"] - 0.04, G, leg=0.075, wdt=0.016, t=0.004)
