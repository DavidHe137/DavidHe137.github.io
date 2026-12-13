"""Household contact audit: bake each clip on the real rat mesh and measure how deep skinned
vertices go into the station props. Usage:
  blender -b --factory-startup -P audit.py -- clip1 clip2 ...
Prints per clip: worst penetration (mm) and the frame, per prop kind."""
import bpy, sys, math
sys.path.insert(0, "/home/user/DavidHe137.github.io/tools/blender")
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/user/DavidHe137.github.io/assets/build/ext/rat_v2.glb", bone_heuristic="TEMPERANCE")
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() == arm and o.visible_get()]
import anim_lib as L
R = L.Rest(arm); L.CURRENT_REST = R
import anim_clips_household as H
scn = bpy.context.scene
scn.render.fps = L.FPS
names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
clips = {f().name: f for f in H.CLIPS} if not names else None
fns = {fn.__name__.replace("clip_", ""): fn for fn in H.CLIPS}


def keys_at(k, t):
    v = 0.0
    for tt, a in (k or []):
        if tt <= t + 1e-6:
            v = a
    return v


def lathe_r(z, r, h, base=0.62):
    u = max(0.0, min(1.0, z / h))
    return r * (base + 0.38 * math.sin(u * math.pi / 2))


meshes = [o for o in meshes if o.name != "body_lowpoly" and not o.name.startswith("whiskers")]
TAILV, DOM = {}, {}
for o in meshes:
    gn = {g.index: g.name for g in o.vertex_groups}
    DOM[o.name] = {v.index: (gn.get(max(v.groups, key=lambda g: g.weight).group, o.name) if v.groups else o.name) for v in o.data.vertices}
    TAILV[o.name] = {i for i, n in DOM[o.name].items() if n.startswith("tail")}
WHO = {}


def verts():
    """skinned vertices (tail excluded: the runtime tail is a verlet that collides with surfaces)"""
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in meshes:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        mw = e.matrix_world
        tv = TAILV.get(o.name, ())
        for v in me.vertices:
            if v.index in tv:
                continue
            w = mw @ v.co
            WHO[id(w)] = DOM[o.name][v.index]
            out.append(w)
        e.to_mesh_clear()
    return out


for nm in names:
    c = fns[nm]()
    L.bake(c, arm)
    st = c.extras.get("station") or {}
    N = c.length
    worst = {}
    def note(kind, depth, fr, v=None):
        if depth > worst.get(kind, (0, 0))[0]:
            worst[kind] = (depth, fr, WHO.get(id(v), "?") if v is not None else "")
    for fr in range(0, N + (0 if c.loop else 1), 2):
        scn.frame_set(fr)
        V = verts()
        t = fr / L.FPS
        # glTF import is Y-up -> Blender Z-up already; armature faces -Y
        # counter: anything below z = -1 mm (except the station sits below for towels)
        vz = min(V, key=lambda v: v.z)
        note("floor", -vz.z, fr, vz)
        if st.get("kind") in ("bowl",):
            cx, cy, _ = st["center"]; r, h = st["r"], st["h"]
            for v in V:
                if 0.0 < v.z < h - 0.001:
                    d = math.hypot(v.x - cx, v.y - cy); w = lathe_r(v.z, r, h)
                    who = WHO.get(id(v), "?")
                    reach = who.startswith(("forearm", "hand", "finger", "head", "jaw", "nose", "ear", "eye", "mouth"))
                    if w - 0.003 < d < w:          # inside the wall material (3 mm)
                        note("bowl_wall", d - (w - 0.003), fr, v)
                    elif d <= w - 0.003 and not reach:   # trunk/upper arm inside the bowl below the rim
                        note("bowl_body", w - d, fr, v)
        if st.get("kind") == "pushload":
            r, h = st["r"], st["h"]
            rk = keys_at(c.extras.get("loadRock"), t); push = keys_at(c.extras.get("loadPush"), t)
            cy = st["y"] - push
            piv = Vector((0, cy - r * 0.62, 0))   # far bottom edge (toward -y) - matches the sheet
            M = Matrix.Rotation(rk, 4, "X")
            Mi = M.inverted()
            for v in V:
                q = Mi @ (v - piv) + piv   # into the bowl's frame
                if 0.0 < q.z < h:
                    d = math.hypot(q.x, q.y - cy)
                    w = lathe_r(q.z, r, h, 0.62)
                    if d < w:
                        note("compost", w - d, fr, v)
        if st.get("kind") == "glass":
            g = st["y"]
            for v in V:
                if v.z > 0.02:
                    note("glass", g - v.y, fr, v)
        tool = None
        if c.tool_name == "sponge":
            p = L.solve_frame(c, R, fr)
            tp, tq = p.tool
            F = tq @ L.TOOL_F0 if hasattr(tq, "to_matrix") else tq
            Rm = F.to_matrix() if hasattr(F, "to_matrix") else F
            ax_d, ax_n, ax_x = Rm.col[1], Rm.col[2], Rm.col[0]
            for v in V:
                q = v - tp
                a, b, x = q.dot(ax_d), q.dot(ax_n), q.dot(ax_x)
                if abs(a) < 0.045 and -0.0175 < b < 0.0095 and abs(x) < 0.03:
                    pen = min(0.045 - abs(a), b + 0.0175, 0.0095 - b, 0.03 - abs(x))
                    note("sponge", pen, fr, v)
    print("AUDIT", nm, {k: (round(v[0] * 1000, 1), v[1], v[2]) for k, v in sorted(worst.items()) if v[0] > 0.0008})
