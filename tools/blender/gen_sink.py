"""Sink corner generators (environment track, unit: sink; SPEC §18 sink station).

Called by kitchen_build.py with the dicts from content/scene/kitchen.json (every key below has a default, so the manifest
only needs what it changes). glTF-space metres throughout (+Y up, camera looks -Z). Facts: docs/facts/environment-sink.json.
Textures: tools/blender/tex_sink.py (sink_wall_*, sink_floor_*, strainer_*, brass_patina_*, brass_polished_*).

    materials()                         K.define() the materials used here (call from kitchen_build.materials()).
    counter_cutter(sink, y0, y1)        the rounded cut-out solid gen_cabinetry booleans out of the butcher block:
                                        bowl rim + `reveal` all round, corner radius concentric with the bowl corners.
    undermount_sink(sink, counter_y, t) 18-ga bowl: bonded flange, tight rim bend (the crisp reveal line), drafted walls,
                                        R`corner` vertical corners + R`cove` floor cove, floor pitched to a rear drain
                                        dimple, basket strainer, optional bottom grid. Sockets socket_sink_basin, socket_drain.
    gooseneck_faucet(faucet, counter_y) unlacquered brass single-hole gooseneck with escutcheon and side valve. The lever is
                                        its own node `faucet_lever` (pivot on the valve axis, extras.axis / extras.full_flow_rad).
                                        Sockets socket_tap_stream (+Z down the stream), socket_faucet_lever_tip.
    soap_dispenser(spec, counter_y)     deck-mounted brass pump.
    compost_bin(spec)                   30 L brushed-steel pedal bin on the floor: node `compost_bin` + node `compost_bin_lid`
                                        (pivot on the rear hinge axis, extras.axis / extras.open_rad). Socket socket_bin.

Moving parts follow the node convention in kitchen_build.join_groups: group "node:<name>", obj["pivot"] = glTF xyz.
Rotation sense is DATA (node extras `axis` + signed `full_flow_rad` / `open_rad`), like the fridge doors' signed angles.
"""
import math

import bmesh
from mathutils import Matrix, Vector

import kitchen_lib as K
from kitchen_lib import B, lathe, tube

WALL_U_M, WALL_V_M = 2.0, 0.27      # metres covered by the sink_wall atlas (tex_sink.py must agree)
# Cool compensation on the sink steels so stainless separates from brass under the 2900 K pendants (a photographer would
# white-balance; three/AgX doesn't). Shared with tex_sink.STEEL_TINT. Set to (1, 1, 1) for physically neutral steel.
STEEL_LOOKDEV_TINT = (0.94, 0.99, 1.08)
WET_BANDS = (0.80, 0.85, 0.90, 0.95)   # tint per 8 mm band, inner → outer (oil/water darkening round the cut-out)
BB_LEN, BB_DEPTH = 3.05, 0.70        # butcher-block atlas metres (gen_cabinetry.counter_uv must agree)

SINK_DEFAULTS = dict(gauge=0.0012, reveal=0.003, corner=0.016, cove=0.016, rim_bend=0.0025, flange=0.02, draft_deg=1.5,
                     pitch=0.006, drain_from_back=0.11, grid=True)
FAUCET_DEFAULTS = dict(height=0.415, reach=0.23, tube_r=0.011, valve_y=0.135, lever_len=0.09, lever_rest_rad=0.42,
                       full_flow_rad=-0.6)
BIN_DEFAULTS = dict(x=-2.3, z=-0.3, radius=0.1465, height=0.63, open_rad=-1.25)


def _d(spec, defaults):
    out = dict(defaults)
    out.update(spec or {})
    return out


def cyl_uv(o, cx, cz, S=0.15, y0=0.0, swap=False):
    """Isotropic cylindrical UVs about a vertical axis: u = arc length / S (at each vertex's own radius), v = y / S.
    Unwraps the seam per face (no smeared wrap quad). K.cyl_uv stretches u ~20x on thin parts (streaky brass)."""
    me = o.data
    uvl = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        vs = [me.vertices[me.loops[li].vertex_index].co for li in p.loop_indices]
        angs = [math.atan2(-v.y - cz, v.x - cx) for v in vs]
        if max(angs) - min(angs) > math.pi:
            angs = [a + 2 * math.pi if a < 0 else a for a in angs]
        for li, v, a in zip(p.loop_indices, vs, angs):
            r = math.hypot(v.x - cx, -v.y - cz)
            rr = max(r, 0.004)
            u, w = a * rr / S, (v.z - y0) / S
            uvl.data[li].uv = (w, u) if swap else (u, w)


def tint_cut_faces(o, s, pad=0.004):
    """Give the counter's sink cut-out walls the oil-darkened `butcher_cut` material (call after counter_uv)."""
    s = _d(s, SINK_DEFAULTS)
    idx = {}
    for nm in ("butcher_cut", "butcher_cut_end"):
        m = K.mat(nm)
        if m.name not in o.data.materials:
            o.data.materials.append(m)
        idx[nm] = list(o.data.materials).index(m)
    g = s["reveal"] + pad
    for p in o.data.polygons:
        c, n = p.center, p.normal
        x, z = c.x, -c.y
        if abs(n.z) < 0.6 and s["x0"] - g < x < s["x1"] + g and s["z0"] - g < z < s["z1"] + g:
            # staves run along x: faces looking along x are end grain (keep counter_uv's end mapping)
            p.material_index = idx["butcher_cut_end" if abs(n.x) > 0.7 else "butcher_cut"]


def ease_cut_edge(o, s, y1, width=0.003):
    """3 mm roundover on the top arris of the sink cut-out only (call right after the boolean, before other bevels)."""
    s = _d(s, SINK_DEFAULTS)
    g = s["reveal"] + 0.0015
    vg = o.vertex_groups.new(name="sink_cut")
    ids = [v.index for v in o.data.vertices if abs(v.co.z - y1) < 1e-4 and s["x0"] - g < v.co.x < s["x1"] + g
           and s["z0"] - g < -v.co.y < s["z1"] + g]
    vg.add(ids, 1.0, "REPLACE")
    m = o.modifiers.new("ease_cut", "BEVEL")
    m.limit_method = "VGROUP"
    m.vertex_group = "sink_cut"
    m.width = width
    m.segments = 4
    m.harden_normals = False
    K.apply_mods(o)
    g2 = o.vertex_groups.get("sink_cut")
    if g2:
        o.vertex_groups.remove(g2)


# ------------------------------------------------------------------------------------------ materials
def materials():
    d = K.define
    d("sink_wall", col="sink_wall_col.jpg", orm="sink_wall_orm.jpg", nrm="sink_wall_nrm.jpg", nrm_strength=0.3, ao=False)
    d("sink_floor", col="sink_floor_col.jpg", orm="sink_floor_orm.jpg", nrm="sink_floor_nrm.jpg", nrm_strength=0.3, ao=False)
    d("strainer", col="strainer_col.jpg", orm="strainer_orm.jpg", nrm="strainer_nrm.jpg", ao=False)
    d("brass_patina", col="brass_patina_col.jpg", orm="brass_patina_orm.jpg", ao=False)
    d("brass_polished", col="brass_polished_col.jpg", orm="brass_polished_orm.jpg", ao=False)
    # tarnish builds toward the deck: same patina, darker and rougher (faces picked by height in _brass_zones)
    d("brass_tarnish", col="brass_patina_col.jpg", orm="brass_patina_orm.jpg", tint=(0.55, 0.5, 0.42, 1), rough=0.55, ao=False)
    t = STEEL_LOOKDEV_TINT
    d("steel_wire", base=(0.58 * t[0], 0.58 * t[1], 0.58 * t[2], 1), rough=0.28, metal=1.0)
    d("steel_satin", base=(0.58 * t[0], 0.58 * t[1], 0.58 * t[2], 1), rough=0.38, metal=1.0)
    d("steel_sink_parts", base=(0.58 * t[0], 0.58 * t[1], 0.58 * t[2], 1), orm="steel_orm.jpg", nrm="steel_nrm.jpg", nrm_strength=0.2, ao=False)
    d("LIQUID_water_beads", base=(1, 1, 1, 1), rough=0.02, transmission=1.0, ior=1.33)
    # oil/water-darkened butcher block in bands round the cut-out (opaque overlay with the counter's own UVs)
    for i, t in enumerate(WET_BANDS):
        d(f"butcher_wet{i}", col="butcher_col.jpg", orm="butcher_orm.jpg", nrm="butcher_nrm.jpg", tint=(t, t * 0.97, t * 0.94, 1), ao=False)
    # oil-darkened butcher block for the sink cut-out faces (wood soaks up water/oil at the cut; facts)
    d("butcher_cut", col="butcher_col.jpg", orm="butcher_orm.jpg", nrm="butcher_nrm.jpg", tint=(0.50, 0.43, 0.38, 1), ao=False)
    d("butcher_cut_end", col="butcher_end_col.jpg", orm="butcher_end_orm.jpg", nrm="butcher_end_nrm.jpg", tint=(0.50, 0.43, 0.38, 1), ao=False)
    d("silicone", base=(0.10, 0.10, 0.10, 1), rough=0.35)
    d("drain_throat", base=(0.012, 0.012, 0.012, 1), rough=0.6)
    d("aerator_mesh", base=(0.05, 0.05, 0.048, 1), rough=0.45, metal=1.0)
    d("bin_plastic", base=(0.028, 0.028, 0.03, 1), rough=0.55)
    d("bin_liner", base=(0.09, 0.09, 0.095, 1), rough=0.6)


# ------------------------------------------------------------------------------------------ rounded-rect rings
def rr_ring(cx, cz, hx, hz, rc, nx=14, nz=10, nc=8):
    """Rounded rectangle (x, z) ring, CCW seen from above, starting at the back-left corner's end. Fixed vertex counts
    (so rings of different size/radius bridge without twisting). Returns [(x, z, s)] with s = arc length."""
    rc = max(min(rc, hx - 1e-4, hz - 1e-4), 1e-4)
    ax, az = hx - rc, hz - rc
    pts = []
    # corners: (centre, start angle); sides between them. Order: back-left → front-left → front-right → back-right.
    corners = [((-ax, -az), -math.pi / 2), ((-ax, az), math.pi), ((ax, az), math.pi / 2), ((ax, -az), 0.0)]
    for ci, ((ccx, ccz), a0) in enumerate(corners):
        # side leading into this corner
        prev = corners[ci - 1]
        # end point of previous corner arc
        pa = prev[1] - math.pi / 2
        p0 = (prev[0][0] + rc * math.cos(pa), prev[0][1] + rc * math.sin(pa))
        p1 = (ccx + rc * math.cos(a0), ccz + rc * math.sin(a0))
        n = nz if abs(p0[0] - p1[0]) < 1e-9 else nx
        for k in range(1, n):
            t = k / n
            pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))
        for k in range(nc + 1):
            a = a0 - (math.pi / 2) * k / nc
            pts.append((ccx + rc * math.cos(a), ccz + rc * math.sin(a)))
    out, s = [], 0.0
    for i, (x, z) in enumerate(pts):
        if i:
            s += math.hypot(x - pts[i - 1][0], z - pts[i - 1][1])
        out.append((cx + x, cz + z, s))
    return out


def counter_cutter(s, y0, y1, name="sink_cutter"):
    """Solid prism for the counter boolean: the bowl rim grown by `reveal` (positive reveal: a sliver of the steel
    rim bend shows below the eased wood edge). Linked in group "tmp"; the caller removes it from K.PARTS."""
    s = _d(s, SINK_DEFAULTS)
    cx, cz = (s["x0"] + s["x1"]) / 2, (s["z0"] + s["z1"]) / 2
    r = s["reveal"]
    ring = rr_ring(cx, cz, (s["x1"] - s["x0"]) / 2 + r, (s["z1"] - s["z0"]) / 2 + r, s["corner"] + r, nc=12)
    bm = bmesh.new()
    lo = [bm.verts.new(B(x, y0 - 0.05, z)) for x, z, _ in ring]
    hi = [bm.verts.new(B(x, y1 + 0.05, z)) for x, z, _ in ring]
    n = len(ring)
    for i in range(n):
        bm.faces.new([lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]])
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.obj_from_bm(name, bm, ["steel_brushed"], "tmp")


# ------------------------------------------------------------------------------------------ bowl
def _bowl_profile(s, yb):
    """[(inset, y, kind)] from the flange's outer edge down the wall and round the cove to the floor edge.
    inset > 0 is inward from the bowl's rim rectangle."""
    rb, rf = s["rim_bend"], s["cove"]
    tan = math.tan(math.radians(s["draft_deg"]))
    yf = yb - s["depth"]
    prof = [(-s["flange"], yb, "w"), (-s["flange"] * 0.5, yb, "w"), (-rb - 0.002, yb, "w")]
    for k in range(7):                                   # rim bend: horizontal flange rolls into the wall
        a = (math.pi / 2) * k / 6
        prof.append((-rb + rb * math.sin(a), yb - rb + rb * math.cos(a), "w"))
    ytop, ybot = yb - rb, yf + rf
    for k in range(1, 6):                                # drafted wall
        y = ytop + (ybot - ytop) * k / 5
        prof.append(((ytop - y) * tan, y, "w"))
    iw = (ytop - ybot) * tan
    for k in range(1, 9):                                # floor cove
        a = (math.pi / 2) * k / 8
        prof.append((iw + rf * (1 - math.cos(a)), yf + rf * (1 - math.sin(a)), "w"))
    return prof, iw + rf, yf


def undermount_sink(s, counter_y, counter_t, G="counter"):
    s = _d(s, SINK_DEFAULTS)
    yb = counter_y - counter_t
    cx, cz = (s["x0"] + s["x1"]) / 2, (s["z0"] + s["z1"]) / 2
    hx, hz = (s["x1"] - s["x0"]) / 2, (s["z1"] - s["z0"]) / 2
    prof, inset_floor, yf = _bowl_profile(s, yb)
    dx, dz = cx, s["z0"] + s["drain_from_back"]
    r_lip = 0.0585                                       # strainer flange OD/2 (114 mm, facts)
    r_dim = 0.078                                        # drain dimple starts here
    y_lip = yf - s["pitch"] - 0.003

    bm = bmesh.new()
    rings, kinds = [], []
    dist = 0.0                                           # profile distance (wall atlas v)
    last = None
    for inset, y, kind in prof:
        rc = s["corner"] - inset
        ring = rr_ring(cx, cz, hx - inset, hz - inset, rc)
        if last is not None:
            dist += math.hypot(inset - last[0], y - last[1])
        last = (inset, y)
        rings.append(([bm.verts.new(B(x, y, z)) for x, z, _ in ring], [sv for _, _, sv in ring], dist, "wall"))
    # floor: lerp each floor-edge vertex toward the drain dimple (keeps the vertex count; floor pitched to the drain)
    edge = rr_ring(cx, cz, hx - inset_floor, hz - inset_floor, max(s["corner"] - inset_floor, 1e-4))
    dirs = []
    for x, z, _ in edge:
        v = Vector((x - dx, z - dz))
        dirs.append((v.normalized(), v.length))
    steps = [(k / 7, yf - s["pitch"] * (k / 7) ** 1.3) for k in range(1, 8)]
    for t, y in steps:                                   # t=1 lands on the dimple start circle
        vs = []
        for (x, z, _), (dv, L) in zip(edge, dirs):
            px = x + (dx + dv.x * r_dim - x) * t
            pz = z + (dz + dv.y * r_dim - z) * t
            vs.append(bm.verts.new(B(px, y, pz)))
        rings.append((vs, None, None, "floor"))
    for rr, yy in ((0.068, yf - s["pitch"] - 0.0018), (r_lip, y_lip)):   # dimple
        rings.append(([bm.verts.new(B(dx + dv.x * rr, yy, dz + dv.y * rr)) for dv, _ in dirs], None, None, "floor"))

    me_faces = []
    n = len(rings[0][0])
    for (a, sa, da, ka), (b, sb, db, kb) in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new([a[i], a[j], b[j], b[i]])
            me_faces.append((f, ka == "wall" and kb == "wall", (sa, da, sb, db, i, j)))
    bm.faces.ensure_lookup_table()
    # orient so faces point into the bowl (up on the floor)
    fl = [f for f, w, _ in me_faces if not w][0]
    fl.normal_update()
    if fl.normal.z < 0:
        for f, _, _ in me_faces:
            f.normal_flip()
    uv = bm.loops.layers.uv.new("UVMap")
    W, D = s["x1"] - s["x0"], s["z1"] - s["z0"]
    for f, is_wall, (sa, da, sb, db, i, j) in me_faces:
        f.material_index = 0 if is_wall else 1
        f.smooth = True
        for lp in f.loops:
            co = lp.vert.co
            gx, gz = co.x, -co.y
            lp[uv].uv = ((gx - s["x0"]) / W, 1 - (gz - s["z0"]) / D)
    # wall UVs: u = perimeter arc length, v = profile distance (non-tiling atlas)
    vinfo = {}
    for vs, sv, dv, kind in rings:
        if kind != "wall":
            continue
        for k, v in enumerate(vs):
            vinfo[v] = (sv[k], dv, k)
    P = rings[0][1][-1] + math.hypot(*(Vector(rings[0][0][0].co.xy) - Vector(rings[0][0][-1].co.xy)))
    for f, is_wall, _ in me_faces:
        if not is_wall:
            continue
        ks = [vinfo[lp.vert][2] for lp in f.loops]
        wrap = max(ks) == n - 1 and min(ks) == 0
        for lp in f.loops:
            sv, dv, k = vinfo[lp.vert]
            u = sv + (P if (wrap and k == 0) else 0.0)
            lp[uv].uv = (u / WALL_U_M, 1 - dv / WALL_V_M)
    o = K.obj_from_bm("sink_bowl", bm, ["sink_wall", "sink_floor"], G)
    _aniso("sink_wall", 0.35)
    m = o.modifiers.new("gauge", "SOLIDIFY")
    m.thickness = s["gauge"]
    m.offset = -1
    m.use_even_offset = True
    m.use_rim = True
    K.apply_mods(o)
    o.data.set_sharp_from_angle(angle=math.radians(60))

    if s.get("wet_bands"):   # off by default: a lifted overlay casts a hairline shadow in Cycles and z-fights in WebGL
        _wet_bands(s, cx, cz, hx, hz, counter_y, G)
    bead = [(x, yb - 0.0006, z) for x, z, _ in rr_ring(cx, cz, hx + s["reveal"] - 0.0006, hz + s["reveal"] - 0.0006,
                                                    s["corner"] + s["reveal"] - 0.0006, nc=12)]
    tube("sink_silicone_bead", bead + [bead[0]], 0.0009, "silicone", G, segs=8, caps=False)
    _drain(s, dx, dz, y_lip, r_lip, G)
    if s.get("water_beads", False):   # off: in the dim night rig refractive beads read as dark pits
        _water_beads(s, cx, cz, hx, hz, yf, dx, dz)
    if s.get("grid"):
        _grid(s, cx, cz, hx, hz, yf, dx, dz, G)
    # basin socket sits on whatever is really there: the top of the nearest grid wire, else the pitched bowl floor
    bz = cz + 0.02
    if s.get("grid"):
        gx = hx - (0.016 + s["cove"])
        wires = [cx - gx + 0.028 + 0.028 * k for k in range(int((2 * gx - 0.04) / 0.028) + 1)]
        bx = min(wires, key=lambda w: abs(w - cx))
        by = yf + 0.016 + 0.0015 + 0.0018            # rail height + wire lift + wire radius (see _grid)
    else:
        bx = cx
        by = _floor_y(o, bx, bz, yb)
    K.socket("socket_sink_basin", (bx, by, bz), tilt=math.pi / 2, w=W - 0.04, h=D - 0.04, grid=bool(s.get("grid")),
             note="bowl floor centre (top of the bottom grid when present); +Z up")
    K.socket("socket_drain", (dx, y_lip + 0.002, dz), tilt=math.pi / 2, r=r_lip, note="basket strainer centre; +Z up")
    return o


def _water_beads(s, cx, cz, hx, hz, yf, dx, dz, n=16, seed=7):
    """A sink is never fully dry at night: flattened water beads (2-6 mm) clustered near the drain and the corners, on the
    pitched floor. Own node `sink_water` (LIQUID_* material, not lightmapped) so the engine can hide/animate it."""
    import random
    rng = random.Random(seed)
    first = None
    pitch = s["pitch"]
    for i in range(n):
        if rng.random() < 0.55:
            a, rr = rng.random() * 6.283, 0.065 + abs(rng.gauss(0, 0.05))
            x, z = dx + math.cos(a) * rr, dz + math.sin(a) * rr
        else:
            x = cx + rng.choice((-1, 1)) * (hx - 0.03 - rng.random() * 0.06)
            z = cz + rng.choice((-1, 1)) * (hz - 0.03 - rng.random() * 0.06)
        x = min(max(x, cx - hx + 0.02), cx + hx - 0.02)
        z = min(max(z, cz - hz + 0.02), cz + hz - 0.02)
        # floor height under the bead (pitched toward the drain)
        rd = math.hypot(x - dx, z - dz)
        reach = max(hx, hz)
        t = min(max(1 - (rd - 0.078) / (reach - 0.078), 0), 1)
        y = yf - pitch * t ** 1.3
        r = rng.uniform(0.001, 0.003)
        h = r * rng.uniform(0.28, 0.42)
        prof = [(0.0, 0.0), (r, 0.0)] + [(r * math.cos(a), h * math.sin(a)) for a in (math.pi / 2 * k / 5 for k in range(1, 6))]
        o = lathe(f"sink_water_bead_{i}", prof, "LIQUID_water_beads", "node:sink_water", segs=16, cx=x, cy=y + 0.0002, cz=z)
        if first is None:
            first = o
            o["pivot"] = (cx, yf, cz)
            o["note"] = "water beads on the bowl floor (LIQUID_*); hide or fade as the scene dries"


def _aniso(name, amount):
    """Anisotropic highlights along UV u (the brushing direction) for Cycles lookdev / KHR_materials_anisotropy."""
    m = K.mat(name)
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if bs.inputs["Tangent"].is_linked:
        return
    tg = nt.nodes.new("ShaderNodeTangent")
    tg.direction_type = "UV_MAP"
    tg.uv_map = "UVMap"
    nt.links.new(tg.outputs[0], bs.inputs["Tangent"])
    bs.inputs["Anisotropic"].default_value = amount


def _wet_bands(s, cx, cz, hx, hz, counter_y, G, x0c=-2.0, z0c=-0.64, step=0.008, lift=0.0003):
    """Oil/water-darkened wood round the cut-out: flat rings just above the top, outside the 3 mm roundover, each a
    slightly darker tint of the SAME butcher-block texture with the counter's own UVs (gen_cabinetry.counter_uv:
    u = (x - counter.x0) / BB_LEN, v = 1 - (z - counter.z0) / BB_DEPTH), so grain runs straight through."""
    r0 = s["reveal"] + 0.0035
    for i, _ in enumerate(WET_BANDS):
        a, b = r0 + i * step, r0 + (i + 1) * step
        ra = rr_ring(cx, cz, hx + a, hz + a, s["corner"] + a, nc=10)
        rb = rr_ring(cx, cz, hx + b, hz + b, s["corner"] + b, nc=10)
        bm = bmesh.new()
        va = [bm.verts.new(B(x, counter_y + lift, z)) for x, z, _ in ra]
        vb = [bm.verts.new(B(x, counter_y + lift, z)) for x, z, _ in rb]
        n = len(va)
        for k in range(n):
            bm.faces.new([va[k], vb[k], vb[(k + 1) % n], va[(k + 1) % n]])
        for f in bm.faces:
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
        uv = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:
            for lp in f.loops:
                x, z = lp.vert.co.x, -lp.vert.co.y
                lp[uv].uv = ((x - x0c) / BB_LEN, 1.0 - (z - z0c) / BB_DEPTH)
        K.obj_from_bm(f"sink_wet_band_{i}", bm, [f"butcher_wet{i}"], G)


def _floor_y(o, x, z, y_from):
    """Ray-cast straight down onto the built bowl mesh (glTF y of the visible floor surface at x, z)."""
    from mathutils.bvhtree import BVHTree
    me = o.data
    bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])
    hit = bvh.ray_cast(B(x, y_from, z), Vector((0, 0, -1)), 1.0)
    return hit[0].z if hit[0] is not None else y_from


def _drain(s, dx, dz, y, r_lip, G):
    """Basket strainer: domed polished flange in the dimple, dark throat, perforated basket with a centre post."""
    lathe("drain_flange", [(0.0445, y - 0.012), (0.0445, y + 0.0008), (0.047, y + 0.0022), (0.052, y + 0.0024),
                           (0.0565, y + 0.0012), (r_lip, y + 0.0002), (r_lip + 0.0004, y - 0.001)],
          "steel_sink_parts", G, segs=64, cx=dx, cz=dz, smooth=70)
    lathe("drain_throat", [(0.0442, y - 0.004), (0.0442, y - 0.07), (0.0, y - 0.07)], "drain_throat", G, segs=48, cx=dx, cz=dz)
    yb = y - 0.047
    lathe("drain_basket", [(0.0405, y - 0.0055), (0.0430, y - 0.0062), (0.0430, y - 0.0080), (0.0405, y - 0.0085),
                           (0.0385, yb + 0.004), (0.0375, yb)], "steel_sink_parts", G, segs=48, cx=dx, cz=dz, smooth=70)
    o = lathe("drain_basket_floor", [(0.0377, yb), (0.0, yb + 0.002)], "strainer", G, segs=48, cx=dx, cz=dz)
    uvl = o.data.uv_layers["UVMap"]
    for p in o.data.polygons:
        for li in p.loop_indices:
            co = o.data.vertices[o.data.loops[li].vertex_index].co
            uvl.data[li].uv = ((co.x - dx) / 0.08 + 0.5, (-co.y - dz) / 0.08 + 0.5)
    lathe("drain_post", [(0.0, yb + 0.002), (0.0045, yb + 0.002), (0.0035, yb + 0.006), (0.0032, y - 0.012),
                         (0.0072, y - 0.0105), (0.0078, y - 0.0085), (0.0060, y - 0.0068), (0.0, y - 0.0064)],
          "steel_sink_parts", G, segs=28, cx=dx, cz=dz)


def _grid(s, cx, cz, hx, hz, yf, dx, dz, G):
    """Stainless bottom grid: a 6 mm perimeter rail 15 mm in from the walls, 3.5 mm wires front-to-back on 24 mm
    pitch, two cross rails, a ring round the drain, black bumper feet."""
    gap = 0.016 + s["cove"]
    gx, gz = hx - gap, hz - gap
    yr = yf + 0.016
    rail = [(x, yr, z) for x, z, _ in rr_ring(cx, cz, gx, gz, 0.02, nx=6, nz=5, nc=5)]
    rail.append(rail[0])
    tube("sink_grid_rail", rail, 0.003, "steel_wire", G, segs=12, caps=False)
    ring_r = 0.070
    ring = [(dx + ring_r * math.cos(a), yr, dz + ring_r * math.sin(a)) for a in (2 * math.pi * k / 72 for k in range(73))]
    tube("sink_grid_drain_ring", ring, 0.0025, "steel_wire", G, segs=10, caps=False)
    yw = yr + 0.0015
    yc = yw - 0.002 - 0.0021                                               # cross rails touch the wires from below
    for i, z in enumerate([cz - gz * 0.62, cz + gz * 0.45]):
        if abs(z - dz) < ring_r:                                             # split round the drain ring
            h = math.sqrt(ring_r ** 2 - (z - dz) ** 2)
            spans = [(cx - gx, dx - h), (dx + h, cx + gx)]
        else:
            spans = [(cx - gx, cx + gx)]
        for k2, (a0, a1) in enumerate(spans):
            tube(f"sink_grid_cross_{i}_{k2}", [(a0, yc, z), (a1, yc, z)], 0.0021, "steel_wire", G, segs=10)
    x = cx - gx + 0.028
    k = 0
    while x < cx + gx - 0.012:
        z0, z1 = cz - gz + 0.002, cz + gz - 0.002
        if abs(x - dx) < ring_r:                                         # wire stops at the drain ring
            h = math.sqrt(ring_r ** 2 - (x - dx) ** 2)
            segs = [(z0, dz - h), (dz + h, z1)]
        else:
            segs = [(z0, z1)]
        for a, b in segs:
            if b - a > 0.01:
                tube(f"sink_grid_wire_{k}", [(x, yw, a), (x, yw, b)], 0.0018, "steel_wire", G, segs=10)
                k += 1
        x += 0.028
    for sx in (-1, 1):                                                       # bumper feet
        for sz in (-1, 1):
            # rubber foot under the rail corner + a bumper sleeve on the rail toward the wall
            fx_, fz_ = cx + sx * (gx - 0.006), cz + sz * (gz - 0.006)
            lathe(f"sink_grid_foot_{sx}_{sz}", [(0.0, yf - 0.002), (0.0052, yf - 0.002), (0.0055, yr - 0.008), (0.0046, yr - 0.002),
                                                 (0.0, yr - 0.0015)], "rubber", G, segs=20, cx=fx_, cz=fz_)
    for sx in (-1, 1):
        tube(f"sink_grid_bumper_x{sx}", [(cx + sx * (gx - 0.0005), yr, cz - 0.012), (cx + sx * (gx + 0.0035), yr, cz - 0.012)],
             0.0042, "rubber", G, segs=14)
    for sz in (-1, 1):
        tube(f"sink_grid_bumper_z{sz}", [(cx, yr, cz + sz * (gz - 0.0005)), (cx, yr, cz + sz * (gz + 0.0035))], 0.0042, "rubber", G, segs=14)


# ------------------------------------------------------------------------------------------ faucet
def _lathe_x(name, profile, mat, G, at, segs=32, smooth=22):
    """Lathe about glTF +X (profile [(r, x_offset)]), placed at `at`. Low smooth angle: machined parts keep crisp
    chamfers (smooth-shading across a 45° chamfer makes valve/lever stacks read as a melted lump)."""
    o = lathe(name, profile, mat, G, segs=segs, smooth=smooth)
    o.data.transform(Matrix.Rotation(math.radians(90), 4, "Y"))      # lathe axis (glTF +Y = Blender +Z) → glTF +X
    o.data.transform(Matrix.Translation(B(*at)))
    return o


def gooseneck_faucet(f, counter_y, G="counter"):
    f = _d(f, FAUCET_DEFAULTS)
    fx, fz, y0 = f["x"], f["z"], counter_y
    tr = f["tube_r"]
    R = f["reach"] / 2
    ytop = y0 + f["height"]
    yarc = ytop - R                                       # arc centre height
    # escutcheon + body column (turned profile with beads)
    lathe("faucet_escutcheon", [(0.0, 0.0), (0.0292, 0.0), (0.0292, 0.0024), (0.0284, 0.0032), (0.0262, 0.0036), (0.0258, 0.0046),
                                (0.0236, 0.0064), (0.0226, 0.0078), (0.0222, 0.0082), (0.0, 0.0082)], "brass_patina", G, segs=56, cx=fx, cy=y0, cz=fz)
    body = [(0.0, 0.008), (0.0215, 0.008), (0.0222, 0.0088), (0.0222, 0.0142), (0.0214, 0.015), (0.0186, 0.0158),
            (0.0182, 0.0168), (0.0182, 0.172), (0.0187, 0.1726), (0.0208, 0.1738), (0.0212, 0.1748), (0.0212, 0.1772), (0.0205, 0.1777), (0.0212, 0.1782),
            (0.0212, 0.1808), (0.0205, 0.1813), (0.0212, 0.1818), (0.0212, 0.1842),
            (0.0207, 0.1852), (0.0186, 0.1862), (tr + 0.0016, 0.214), (tr + 0.0012, 0.2165), (tr + 0.0012, 0.232), (0.0, 0.232)]
    lathe("faucet_body", body, "brass_patina", G, segs=48, cx=fx, cy=y0, cz=fz, smooth=40)
    # valve boss on the +X side
    yv = y0 + f["valve_y"]
    _lathe_x("faucet_valve", [(0.0, 0.0), (0.0155, 0.0), (0.0155, 0.0262), (0.0149, 0.0268), (0.0, 0.0268)],
             "brass_patina", G, (fx + 0.0095, yv, fz), segs=48)
    # gooseneck: straight riser, half-circle arc, short drop
    pts = [(fx, y0 + 0.226, fz), (fx, y0 + 0.25, fz), (fx, yarc - 0.02, fz), (fx, yarc, fz)]
    for i in range(1, 37):
        a = math.pi * i / 36
        pts.append((fx, yarc + R * math.sin(a), fz + R - R * math.cos(a)))
    yend = yarc - 0.035
    pts += [(fx, yarc - 0.012, fz + 2 * R), (fx, yend, fz + 2 * R)]
    tube("faucet_neck", pts, tr, "brass_patina", G, segs=36, caps=False, smooth=70)
    # spout nozzle (handled → polished) + recessed aerator screen
    tipz = fz + 2 * R
    lathe("faucet_nozzle", [(tr - 0.0003, 0.002), (tr + 0.0004, 0.0), (tr + 0.0012, -0.003), (tr + 0.0012, -0.016),
                            (tr + 0.0004, -0.0185), (tr - 0.0014, -0.019), (tr - 0.0016, -0.0175), (0.0, -0.0175)],
          "brass_polished", G, segs=40, cx=fx, cy=yend, cz=tipz, smooth=50)
    lathe("faucet_aerator", [(0.0, -0.0172), (tr - 0.0018, -0.0172)], "aerator_mesh", G, segs=32, cx=fx, cy=yend, cz=tipz)
    ytip = yend - 0.019
    K.socket("socket_tap_stream", (fx, ytip, tipz), tilt=-math.pi / 2, flow_gpm=1.5, r=tr - 0.0018,
             note="aerator outlet; local +Z points down the stream")
    _lever(f, fx + 0.036, yv, fz)
    _brass_uvs("faucet_", fx, fz)
    _brass_zones("faucet_", y0, fz)


def _brass_zones(prefix, y0, fz, low=0.03):
    """Use-driven finish on patina parts: tarnish in the lowest `low` m (escutcheon, foot of the body, splash zone),
    handled/polished on the front of the collar band (where a hand steadies the faucet)."""
    for o in K.PARTS:
        if not o.name.startswith(prefix) or not o.data.materials or o.data.materials[0].name != "brass_patina":
            continue
        me = o.data
        for nm in ("brass_tarnish", "brass_polished"):
            if nm not in me.materials:
                me.materials.append(K.mat(nm))
        it = list(me.materials).index(me.materials["brass_tarnish"])
        ip = list(me.materials).index(me.materials["brass_polished"])
        for p in me.polygons:
            y, z = p.center.z, -p.center.y
            if y < y0 + low:
                p.material_index = it
            elif o.name.endswith("_body") and y0 + 0.172 < y < y0 + 0.186 and z > fz + 0.008:
                p.material_index = ip


def _brass_uvs(prefix, cx, cz, S=0.12):
    """Re-UV brass parts at a real-world scale so the patina mottling reads as patina, not stretched streaks."""
    for o in K.PARTS:
        if not o.name.startswith(prefix):
            continue
        if o.name.endswith(("_escutcheon", "_body", "_nozzle", "_head")):
            cyl_uv(o, cx, cz, S)
        else:
            K.world_uv(o, size=S)


def _lever(f, px, py, pz):
    """Side lever as node `faucet_lever`. Built pointing forward (+Z), then tipped down by lever_rest_rad about +X
    (rest = off). The engine lifts it by rotating about extras.axis toward extras.full_flow_rad (negative = tip up)."""
    G = "node:faucet_lever"
    rest = f["lever_rest_rad"]
    L = f["lever_len"]
    rot = Matrix.Rotation(rest, 4, "X")                   # Blender X == glTF X; +angle tips +Z (glTF) down
    cap = _lathe_x("faucet_lever_cap", [(0.0, 0.0), (0.0158, 0.0), (0.0158, 0.0045), (0.0150, 0.0053), (0.0112, 0.0056),
                                       (0.0108, 0.0062), (0.0, 0.0062)], "brass_polished", G, (px, py, pz), segs=48)
    cap["pivot"] = (px, py, pz)
    cap["axis"] = [1.0, 0.0, 0.0]
    cap["full_flow_rad"] = f["full_flow_rad"]
    cap["note"] = "rotate about local axis by 0 (off) .. full_flow_rad (full flow); negative lifts the forward-pointing lever"
    # crisp cylindrical hub with chamfered ends on the cap
    hub = _lathe_x("faucet_lever_hub", [(0.0, 0.0), (0.0080, 0.0), (0.0085, 0.0005), (0.0085, 0.0098), (0.0079, 0.0104),
                                       (0.0, 0.0104)], "brass_polished", G, (px + 0.006, py, pz), segs=40)
    xl = px + 0.006 + 0.0052
    # straight tapered blade from the hub (6 mm thick, 9 -> 6 mm deep), rounded edges via a squashed tube
    arm = [(xl, py, pz + 0.006 + t * (L - 0.014)) for t in (k / 8 for k in range(9))]
    o = tube("faucet_lever_arm", arm, lambda t: 0.0056 - 0.0014 * t, "brass_polished", G, segs=24, caps=False, smooth=70)
    for v in o.data.vertices:
        v.co.x = xl + (v.co.x - xl) * 0.72
    tipz = arm[-1][2]
    # defined knob at the end
    end = lathe("faucet_lever_end", [(0.0, -0.002), (0.0034, -0.002), (0.0056, 0.0015), (0.0062, 0.0055), (0.0056, 0.0092),
                                     (0.0034, 0.0118), (0.0, 0.0124)], "brass_polished", G, segs=32)
    end.data.transform(Matrix.Rotation(math.radians(90), 4, "X"))   # lathe +Y (glTF) → +Z (glTF)
    end.data.transform(Matrix.Translation(B(xl, py, tipz)))
    for part in (cap, hub, o, end):
        part.data.transform(Matrix.Translation(-B(px, py, pz)))
        part.data.transform(rot)
        part.data.transform(Matrix.Translation(B(px, py, pz)))
    # rest-pose tip (where two rats push up)
    tip = Vector((0.0, 0.0, tipz + 0.012 - pz))           # glTF local (y, z) offsets
    c, s_ = math.cos(rest), math.sin(rest)
    ty, tz = tip.y * c - tip.z * s_, tip.y * s_ + tip.z * c
    K.socket("socket_faucet_lever_tip", (xl, py + ty, pz + tz), parent_node="faucet_lever",
             note="lever tip at rest (off); rats push it up. Follows faucet_lever when parented by the build")


# ------------------------------------------------------------------------------------------ soap dispenser
def soap_dispenser(spec, counter_y, G="counter"):
    if not spec:
        return
    x, z, y0 = spec["x"], spec["z"], counter_y
    lathe("soap_escutcheon", [(0.0, 0.0), (0.0235, 0.0), (0.0235, 0.0022), (0.0228, 0.0030), (0.0208, 0.0034), (0.0204, 0.0044),
                              (0.0186, 0.0060), (0.0178, 0.0072), (0.0, 0.0072)], "brass_patina", G, segs=48, cx=x, cy=y0, cz=z)
    lathe("soap_body", [(0.0, 0.007), (0.0152, 0.007), (0.0148, 0.0085), (0.0148, 0.066), (0.0156, 0.0668), (0.0160, 0.0680),
                        (0.0160, 0.0715), (0.0, 0.0715)], "brass_patina", G, segs=48, cx=x, cy=y0, cz=z, smooth=40)
    # pump head: crisp cylinder with a shallow domed, chamfered cap (polished: it's pressed every day)
    lathe("soap_head", [(0.0, 0.0715), (0.0172, 0.0715), (0.0176, 0.0722), (0.0176, 0.0880), (0.0168, 0.0892), (0.0150, 0.0902),
                        (0.0100, 0.0922), (0.0, 0.0930)], "brass_polished", G, segs=48, cx=x, cy=y0, cz=z, smooth=40)
    yn = y0 + 0.081
    tube("soap_nozzle", [(x, yn, z + 0.016), (x, yn + 0.0005, z + 0.04), (x, yn - 0.003, z + 0.055), (x, yn - 0.012, z + 0.064),
                         (x, yn - 0.018, z + 0.066)], lambda t: 0.0034 - 0.0006 * t, "brass_polished", G, segs=20, smooth=60)
    _brass_uvs("soap_", x, z)
    _brass_zones("soap_", y0, z)


# ------------------------------------------------------------------------------------------ compost bin
def compost_bin(spec=None):
    """30 L round pedal bin (facts: Brabantia newIcon 30 L) on the floor. Nodes compost_bin (body, origin on the floor
    centre) and compost_bin_lid (origin on the rear hinge axis). socket_bin at the opening."""
    b = _d(spec, BIN_DEFAULTS)
    x, z, r, H = b["x"], b["z"], b["radius"], b["height"]
    G = "node:compost_bin"
    first = lathe("compost_bin_shell", [(0.0, 0.022), (r - 0.004, 0.022), (r - 0.0005, 0.035), (r, 0.06), (r, H - 0.018),
                                        (r + 0.0018, H - 0.012), (r + 0.0025, H - 0.005), (r + 0.0012, H), (r - 0.003, H - 0.001)],
                  "steel_brushed", G, segs=64, cx=x, cz=z, smooth=40, uv_scale=0.25)
    first["pivot"] = (x, 0.0, z)
    first["note"] = "pedal bin body; the lid is node compost_bin_lid"
    _solidify(first, 0.0008)
    lathe("compost_bin_base", [(0.0, 0.001), (r - 0.002, 0.0), (r + 0.003, 0.002), (r + 0.004, 0.012), (r + 0.003, 0.026),
                               (r - 0.001, 0.029), (0.0, 0.029)], "bin_plastic", G, segs=64, cx=x, cz=z)
    liner = lathe("compost_bin_liner", [(0.0, 0.07), (r - 0.012, 0.07), (r - 0.010, H - 0.03), (r - 0.007, H - 0.004),
                                        (r - 0.002, H - 0.002)], "bin_liner", G, segs=48, cx=x, cz=z)
    _solidify(liner, 0.003)
    # pedal (front, +Z): stamped steel arm with a black tread, pivoting in the base
    pz0 = z + r - 0.01
    K.box("compost_bin_pedal", x - 0.045, x + 0.045, 0.016, 0.027, pz0, pz0 + 0.055, "steel_brushed", G, bevel=0.0045, segs=3)
    K.box("compost_bin_tread", x - 0.04, x + 0.04, 0.026, 0.0295, pz0 + 0.014, pz0 + 0.052, "bin_plastic", G, bevel=0.0015, segs=2)
    # rear hinge housing
    hz = z - r - 0.007
    K.box("compost_bin_hinge", x - 0.038, x + 0.038, H - 0.04, H + 0.002, hz - 0.006, hz + 0.014, "bin_plastic", G, bevel=0.004, segs=3)
    # lid (own node, pivot on the hinge axis)
    GL = "node:compost_bin_lid"
    lid = lathe("compost_bin_lid", [(0.0, H + 0.034), (0.05, H + 0.0315), (0.095, H + 0.024), (0.125, H + 0.0145),
                                    (r - 0.002, H + 0.006), (r + 0.003, H + 0.0035), (r + 0.004, H + 0.0005), (r + 0.004, H - 0.006),
                                    (r + 0.0025, H - 0.0068)], "steel_brushed", GL, segs=64, cx=x, cz=z, smooth=40, uv_scale=0.25)
    _solidify(lid, 0.0008)
    lid["pivot"] = (x, H + 0.002, hz)
    lid["axis"] = [1.0, 0.0, 0.0]
    lid["open_rad"] = b["open_rad"]
    lid["note"] = "rotate about local axis from 0 (closed) to open_rad (open; negative lifts the front)"
    for o in K.PARTS:
        if o.name.startswith("compost_bin_") and o.name.endswith(("_shell", "_liner", "_base")):
            cyl_uv(o, x, z, 0.2, swap=True)
        elif o.name == "compost_bin_lid":
            cyl_uv(o, x, z, 0.2)                       # spun (circumferential) finish on the lid
    K.socket("socket_bin", (x, H, z), tilt=math.pi / 2, r=r - 0.012, note="bin opening centre (+Z up); lift compost_bin_lid first")


def _solidify(o, t):
    m = o.modifiers.new("t", "SOLIDIFY")
    m.thickness = t
    m.offset = -1
    m.use_even_offset = True
    K.apply_mods(o)
