"""Tomato unit clips, v2 (SPEC §18 step 3, §20b quadruped rats). FIRST PASS (blocking).

Rats: scorer, blancher, peeler_1, peeler_2, chopper. Recipe data: content/scene/animation/tomato.json
(station places regenerated from the build meta: `python3 tools/blender/anim_clips_tomato.py --fragment meta.json`,
 where meta.json is `anim_build.py ... --meta meta.json`; tasks/objects in the fragment are hand-edited).
Notes: docs/agent-notes/animation-tomato.md. (The upright v1 clips are in git history before 4281870.)

All work is reared on the haunches with both front paws together; big tools are crew jobs:
  score_lead   / score_partner   paring knife (dyn_knife): lead paws on grips 0/1, partner on 2/3.
                                  Two short strokes across the top of the tomato ('contact' x2, 'scored').
  scoop_lead   / scoop_partner   spider: basket edge down beside the tomato, the partner nudges it in
                                  ('scoop'), both lift.
  dip_lead     / dip_partner     SOLO dip (the tin-can step holds one rat): spider into the boiling pot,
                                  lower ('lower'), steam flinches, swirl, lift ('lift'), drip. dip_partner
                                  watches from the deck and flinches with it (no tool).
  ice_lead     / ice_partner     spider into the ice bath, a shiver, lift, tip the tomato out onto the
                                  counter ('release', event `at` = where it leaves the basket).
  peel_tug                        one rat: grab a skin strip at the X with both paws/teeth, tug back on
                                  the haunches, it tears free ('peel') -> a little tumble back, recover.
  wedge_lead   / wedge_rock      knife press-chop: lift the blade level over the tomato, both rats drop
                                  their weight (partner on socket_brace_spine) ('contact' x3, 'cut1..3'),
                                  two small rocks; then the blade laid flat sweeps the wedges aside ('slide').

GRIP-FIRST (v2.3 arms are ~2.7 cm): every tool key hangs the tool off a reachable paw point measured
on the FK-posed body key (reach()); stations (tomato/pot/bowl distances) are DERIVED from the
contact frames and exported in extras.station; --fragment turns them into tomato.json places.

Authoring is rest-agnostic (§20b, §21): lengths from anim_lib.CURRENT_REST, posture with absolute
aim.* channels (Body below, the eggs unit's helper pattern). Root space = Blender armature axes:
-Y forward, +X the rat's left, +Z up. F(x, fwd, z) writes points with forward positive.
Tool frames: tool channel (x,y,z, ex,ey,ez) = the tool origin (props grip origin) and rotation applied
to TOOL_F0; a dyn point at z = g lies at tool_pos + q @ (0, -g, 0).
"""
import sys, os, math


def _fragment(meta_path, frag_path=None, obs_path=None):
    """recompute the station-dependent places of tomato.json from the build meta (plain python).
    obs_path: the director's obstacle boxes (danceData().obstacles as JSON, {obs: [...]}) -- crew
    spots then pick the yaw at which the lead AND the partner stand clear of every col_* proxy."""
    import json
    here = os.path.dirname(os.path.abspath(__file__))
    frag_path = frag_path or os.path.join(here, "..", "..", "content", "scene", "animation", "tomato.json")
    meta = json.load(open(meta_path))
    st = {k: v.get("extras", v).get("station") for k, v in meta.items() if isinstance(v, dict)}
    d = json.load(open(frag_path))
    P = d["places"]
    r4 = lambda v: [round(x, 4) for x in v]
    obs = []
    if obs_path:
        raw = json.load(open(obs_path))
        obs = [(b["min"], b["max"], b["name"]) for b in raw.get("obs", raw)]
    RAT_R = 0.032                      # chubby reared rat footprint (+ a little air)

    def clear(x, z, y, r=RAT_R):
        for mn, mx, _ in obs:
            if mx[1] < y + 0.005 or mn[1] > y + 0.12:          # not at this rat's height band
                continue
            if mn[0] - r < x < mx[0] + r and mn[2] - r < z < mx[2] + r:
                return False
        return True

    def rot(yaw, xl, fwd):            # rat-local (left, forward) -> world (dx, dz)
        a = math.radians(yaw)
        return (xl * math.cos(a) + fwd * math.sin(a), -xl * math.sin(a) + fwd * math.cos(a))

    def place_for(T, yaw, local_bl):  # rat place so that the Blender-root point local_bl lands on world T (x, z)
        dx, dz = rot(yaw, local_bl[0], -local_bl[1])
        return (T[0] - dx, T[1] - dz)

    PARTNER = (0.070, 0.020)           # meta crew.partnerAt (left, forward)

    def crew_spot(T, local_bl, y, prefer, partner=True, others=()):
        """yaw nearest `prefer` (15 deg steps) with lead + partner clear of props and of `others`"""
        for dy in sorted(range(-180, 180, 15), key=lambda v: abs(v)):
            yaw = (prefer + dy) % 360
            a = place_for(T, yaw, local_bl)
            pts = [a] + ([(a[0] + rot(yaw, *PARTNER)[0], a[1] + rot(yaw, *PARTNER)[1])] if partner else [])
            tails = [(p_[0] + rot(yaw, 0, -back)[0], p_[1] + rot(yaw, 0, -back)[1]) for p_ in pts for back in (0.07, 0.12)]   # tails lie behind
            if all(clear(px, pz, y) for px, pz in pts) and all(clear(px, pz, y, 0.008) for px, pz in tails) and all(math.hypot(px - ox, pz - oz) > 0.06 for px, pz in pts for ox, oz in others):
                return a, yaw
        return place_for(T, prefer, local_bl), prefer

    CT, RD = 0.92, 0.955
    # the score tomatoes: base fetch slots (score_station + (-0.07/0/0.07, -0.06))
    SS = (0.02, -0.32)
    toms = [(SS[0] + dx, SS[1] - 0.06) for dx in (-0.07, 0.0, 0.07)]
    for k, T in enumerate(toms, 1):
        a, yw = crew_spot(T, st["score_lead"]["tomato"], CT, 90, others=[t for t in toms if t != T])
        P[f"score_{k}"] = {"at": r4([a[0], CT, a[1]]), "yaw": yw, "inside": True}
    # staging row on the range deck BEHIND the wok (wok col hull covers the deck front), left of the pot
    stages = [(1.27 + 0.07 * (k - 1), -0.53) for k in (1, 2, 3)]
    for k, S_ in enumerate(stages, 1):
        P[f"stage_{k}"] = {"at": r4([S_[0], RD, S_[1]]), "note": "scored tomato waits here for the spider (range deck behind the wok)"}
        b, yw = crew_spot(S_, st["scoop_lead"]["tomato"], RD, 90, partner=False, others=[t for t in stages if t != S_])
        P[f"scoop_{k}"] = {"at": r4([b[0], RD, b[1]]), "yaw": yw, "inside": True}
    # peel on open counter in front of the score area (the ice bath is boxed in by the kettle + plate)
    drop = (0.15, -0.14)
    P["ice_drop"] = {"at": r4([drop[0], CT, drop[1]]), "note": "the iced tomato is set down here for peeling (open counter)"}
    pt = st["peel_tug"]["tomato"]
    used = []
    for nm, yw0 in (("peel_a", 230), ("peel_b", 130)):
        a, yw = crew_spot(drop, pt, CT, yw0, partner=False, others=used + [drop])
        used.append(a)
        P[nm] = {"at": r4([a[0], CT, a[1]]), "yaw": yw, "inside": True}
    P["skin_pile"] = {"at": r4([drop[0] - 0.08, CT, drop[1] + 0.05]), "note": "torn skins wait here; one trip to the compost at the end"}
    # board: the chopper stands so the tomato sits under the blade's middle; wedges slide +x
    w = st["wedge_lead"]
    for k in (1, 2, 3):
        c = P[f"cut_{k}"]["at"]
        a = place_for((c[0], c[2]), 0, w["tomato"])
        P[f"cut_stand_{k}"] = {"at": r4([a[0], CT, a[1]]), "yaw": 0, "inside": True}
        P[f"slide_{k}"] = {"at": r4([c[0] + (w["slideTo"][0] - w["tomato"][0]), c[1], c[2]])}
    json.dump(d, open(frag_path, "w"), indent=1)
    for k in sorted(P):
        if any(k.startswith(p_) for p_ in ("score_", "scoop_", "stage_", "peel_", "ice_drop", "skin_pile")):
            v = P[k]
            print(f"  {k:10s} at={v['at']} yaw={v.get('yaw', '-')} clear={clear(v['at'][0], v['at'][2], v['at'][1]) if obs else '?'}")
    print("fragment places updated:", frag_path)


if __name__ == "__main__" and "--fragment" in sys.argv:
    _fragment(sys.argv[sys.argv.index("--fragment") + 1], obs_path=sys.argv[sys.argv.index("--obs") + 1] if "--obs" in sys.argv else None)
    sys.exit(0)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_lib as L
from anim_lib import Clip, Curve
from anim_common import FAST, EASE, HIT, tool_from_dir
from mathutils import Vector, Quaternion
import anim_clips_quad as Q

FPS = L.FPS

# ------------------------------------------------------------------ props (§16 real sizes, props @ 8dc58ad+)
KNIFE_GRIPS = (-0.044, -0.0307, -0.0173, -0.004)   # dyn_knife socket_grip_0..3 (z along the handle)
KNIFE_TIP, KNIFE_EDGE, KNIFE_BRACE = 0.0856, 0.018, (0.008, 0.03)   # tip z; edge below the axis; brace (y, z)
SPIDER_GRIPS = (-0.030, 0.0017, 0.0333, 0.065)
SPIDER_BASKET, SPIDER_SLOT = 0.19, [0, 0.164, -0.005]   # props 9ea0d0e: basket floor 18 mm deeper (was lift 0.013)   # see v1 notes: contents inherit the tool axes
TOM_R, TOM_H = 0.028, 0.0504
POT_R, POT_HT, POT_WATER = 0.112, 0.1705, 0.125
ICE_R, ICE_RIM, ICE_WATER = 0.104, 0.076, 0.050
STEP_H = 0.107          # props stand_blancher top above the grate (1.062 - 0.955)
BOARD_T = 0.042
# ------------------------------------------------------------------ station layout (lead root space)
PARTNER_AT = (0.070, -0.020)   # partner spot: left of the lead, a touch forward (chubby rats ~7 cm apart)
TOOL_HEAD = 35                 # tools point forward-left, between the two rats
SCORE_TOM = 0.115              # tomato distance along the tool heading (knife tip reaches its top)
PAW_H = 0.075                  # reared paws together: working height (character v0.1: ~0.085 max)


def F(x, fwd, z):
    return (x, -fwd, z)


def _gl(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


def tdir(pitch, head):
    p, h = math.radians(pitch), math.radians(head)
    return Vector(F(math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), -math.sin(p)))


def tool_pose(origin, pitch, head, roll=0.0):
    d = tdir(pitch, head)
    up = Vector((0, 0, 1))
    up = (up - d * up.dot(d)).normalized()
    up = Quaternion(d, math.radians(-roll)) @ up
    return tool_from_dir(tuple(origin), d, up)


def along(t, g, side=0.0, lift=0.0):
    """root-space point at dyn z = g on the tool channel value t (+side = tool +X, lift = tool +Z)"""
    q = L.E(*t[3:6])
    return Vector(t[:3]) + q @ Vector((side, -g, lift))


def from_grip(grip_pt, g, pitch, head, roll=0.0):
    """tool value so that dyn z = g sits at grip_pt"""
    d = tdir(pitch, head)
    return tool_pose(Vector(grip_pt) - d * g, pitch, head, roll)


# ------------------------------------------------------------------ posture helpers (rest-agnostic)
def R_():
    R = L.CURRENT_REST
    assert R is not None, "anim_clips_tomato needs anim_lib.CURRENT_REST (run via anim_build.py)"
    return R


def _dir_up(lean, yaw=0.0, side=0.0):
    a, s = math.radians(lean), math.radians(side)
    v = Vector((math.sin(s), -math.sin(a) * math.cos(s), math.cos(a) * math.cos(s)))
    return tuple(L.E(0, 0, yaw) @ v)


def _dir_fwd(pitch, yaw=0.0):
    a = math.radians(pitch)
    return tuple(L.E(0, 0, yaw) @ Vector((0, -math.cos(a), math.sin(a))))


def _euler_to(rest_vec, want):
    q = Vector(rest_vec).normalized().rotation_difference(Vector(want).normalized())
    return tuple(math.degrees(x) for x in q.to_euler("XYZ"))


def tail_aims(R, sway=0.0, lift=0.0, curl=0.0):
    out = {}
    names = [f"tail_{i:02d}" for i in range(1, 15) if R.has(f"tail_{i:02d}")]
    n = max(len(names), 1)
    b = Vector((0.0, 0.8, -0.6)).normalized()
    for i, nm in enumerate(names):
        k = i / max(n - 1, 1)
        d = b.lerp(Vector((0, 1, 0)), min(1.0, k * 2.2))
        d.z += lift * math.sin(math.pi * min(1.0, k * 1.4))
        d.x += sway * (0.25 + 1.4 * k) + curl * max(0.0, k - 0.6) * 2.5
        out["aim." + nm] = tuple(d.normalized())
    return out


class Body:
    """reared posture from acting parameters, measured from the rig being baked"""

    def __init__(self):
        R = self.R = R_()
        self.m = Q.measure(R)
        self.hips_rest = R.head("spine_01") - R.head("hips")
        self.hz = self.m["ankle_z"] + 0.42 * self.m["hind_len"] - self.m["hip_z"]
        self.feet = {}
        for s, sg in (("L", 1), ("R", -1)):
            ax = R.head(f"foot.{s}")
            self.feet[s] = (sg * self.m["hip_w"] * 0.85 - ax.x, -0.022 - ax.y + 0.006, 0.0, sg * -14.0, 0.0, 0.0)

    def rear(self, lean=12.0, curl=0.0, yaw=0.0, side=0.0, dy=0.0, dz=0.0, dx=0.0, head=-8.0, head_yaw=0.0, head_roll=0.0, tail=None, feet=None):
        R = self.R
        out = {"hips.loc": (dx, 0.006 + dy, self.hz + dz)}
        out["hips"] = _euler_to(self.hips_rest, _dir_up(lean - 10, yaw * 0.3, side * 0.5))
        for i, b in enumerate(("spine_01", "spine_02", "chest")):
            out["aim." + b] = _dir_up(lean + curl * (i + 1), yaw * (0.5 + 0.25 * i), side * (0.7 + 0.15 * i))
        out["aim.neck"] = _dir_up(lean + 22, yaw, side)
        hd = Vector(_dir_fwd(head, yaw + head_yaw))
        if head_roll:
            hd.x += math.sin(math.radians(head_roll)) * 0.7
        out["aim.head"] = tuple(hd.normalized())
        out.update(tail_aims(R, **(tail or {})))
        for s, sg in (("L", 1), ("R", -1)):
            f = (tuple((feet or {}).get(s, (0, 0))) + (0.0, 0.0, 0.0))[:3]
            fb = self.feet[s]
            out[f"foot.{s}"] = (fb[0], fb[1], fb[2] + f[2], fb[3], f[0], f[1])
            out[f"knee.{s}"] = (0.5 * sg, -1, 0.5)
        return out


# ------------------------------------------------------------------ reach (v2.3: arms are short)
# Tool clips are authored GRIP-FIRST: each body key is FK-posed, the paws' mean point is placed
# where the arms can actually be (chest-relative, clamped to the arm length from the shoulders),
# and the tool hangs off that point with its working end solved to a height (land()). Stations
# (tomato / pot / bowl distances) are then derived from the contact frames, never assumed.
REACH_FWD, REACH_DZ, REACH_K = 0.034, -0.018, 0.90   # paws at belly height, well ahead of the chest (muzzle clear)


def posed(B, kw, names=("chest", "upper_arm.L", "upper_arm.R", "head")):
    out = B.rear(**kw)
    R = B.R
    pose = L.Pose(R)
    pose.hips_loc = Vector(out["hips.loc"])
    pose.D["hips"] = L.E(*out["hips"])
    Dc, P = pose.fk()
    for n in R.order:
        k = "aim." + n
        if k in out:
            b = R.bones[n]
            ref = L.AIM_REF.get(n)
            y0 = ((R.head(ref) if ref and R.has(ref) else b["tail"]) - b["head"]).normalized()
            pose.set_total(n, y0.rotation_difference(Vector(out[k]).normalized()), Dc)
            Dc, P = pose.fk()
    return {n: P[n].copy() for n in names}


def arm_len(R):
    """upper arm + forearm (the rest pose is bent, so the shoulder->wrist chord under-counts)"""
    return (R.head("forearm.L") - R.head("upper_arm.L")).length + (R.head("hand.L") - R.head("forearm.L")).length


def reach(B, kw, fwd=0.0, dz=0.0, x=0.0):
    """paws' mean point for body pose kw: chest-relative, clamped into the arms' reach"""
    P = posed(B, kw)
    yaw = math.radians(kw.get("yaw", 0.0))
    f = REACH_FWD + fwd
    want = P["chest"] + Vector((x - math.sin(yaw) * f, -math.cos(yaw) * f, REACH_DZ + dz))
    S = (P["upper_arm.L"] + P["upper_arm.R"]) * 0.5
    v = want - S
    lim = REACH_K * arm_len(B.R)
    return S + v.normalized() * lim if v.length > lim else want


def reach_curve(B, body_keys, extra=None):
    """Curve of reach points over the clip; extra: {frame: dict(fwd, dz, x)} offsets at body keys"""
    ks = []
    for f, kw, m in body_keys:
        o = (extra or {}).get(f, {})
        ks.append((f, tuple(reach(B, kw, **o))) + ((m,) if m else ()))
    return Curve(ks, None)


def land(G, head, z, Lg):
    """point at height z, straight out along heading `head` (deg) from G, at distance Lg from G"""
    dz = max(-Lg * 0.999, min(Lg * 0.999, z - G[2]))
    h = math.sqrt(Lg * Lg - dz * dz)
    a = math.radians(head)
    return Vector(G) + Vector(F(math.sin(a) * h, math.cos(a) * h, 0)) + Vector((0, 0, dz))


def hang(G, g_paw, end, g_end, roll=0.0):
    """tool value: dyn z = g_paw at G, aimed so dyn z = g_end lies toward `end`"""
    d = (Vector(end) - Vector(G)).normalized()
    up = Vector((0, 0, 1))
    up = (up - d * up.dot(d)).normalized()
    up = Quaternion(d, math.radians(-roll)) @ up
    return tool_from_dir(tuple(Vector(G) - d * g_paw), d, up)


def grip_keys(rc, frames, g_paw, g_end):
    """frames: (fr, end_z, heading, roll[, mode][, dict(fwd=, dz=, x=) grip offset]) -> tool keys"""
    out = []
    for fr_ in frames:
        fr, z, head, roll = fr_[:4]
        rest = list(fr_[4:])
        off = rest.pop() if rest and isinstance(rest[-1], dict) else {}
        G = Vector(rc(fr)) + Vector((off.get("x", 0.0), -off.get("fwd", 0.0), off.get("dz", 0.0)))
        if isinstance(z, tuple):          # ("rel", dz): end height relative to the paws
            z = G.z + z[1]
        end = land(G, head, z, g_end - g_paw)
        out.append((fr, hang(G, g_paw, end, g_end, roll)) + tuple(rest))
    return out


def paws(R, R_tgt, L_tgt, hand_R=(-60, 0, 90), hand_L=(-60, 0, -90)):
    out = {}
    for s, t, hnd, sg in (("R", R_tgt, hand_R, -1), ("L", L_tgt, hand_L, 1)):
        w = Vector(t) + Vector((0, 0.002, 0.004))
        out[f"arm.{s}"] = tuple(w - R.head(f"hand.{s}"))
        out[f"hand.{s}"] = hnd
        out[f"elbow.{s}"] = (0.6 * sg, 0.3, -1.0)
    return out


def ears(c, keys):
    c.poses([(k[0], {"ear_01.L": (k[1][0], 0, -k[1][1]), "ear_01.R": (k[2][0], 0, k[2][1]), "ear_02.L": (k[1][0] * 0.6, 0, 0), "ear_02.R": (k[2][0] * 0.6, 0, 0)}, k[3] if len(k) > 3 else "auto") for k in keys])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.5, "ear_02.L": 2.5, "ear_02.R": 3.5})


def twitch(c, frames, amt=0.9):
    keys = [(0, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)})]
    for f in frames:
        keys += [(f - 1, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)}), (f + 1, {"face.nose_twitch": amt, "nose": (8, 0, 0)}, FAST), (f + 3, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)})]
    c.poses(keys)


def blinks(c, frames):
    keys = [(0, {"face.blink_L": 0.0, "face.blink_R": 0.0})]
    for f in frames:
        keys += [(f - 1, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (f + 1, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST), (f + 4, {"face.blink_L": 0.0, "face.blink_R": 0.0}, EASE)]
    c.poses(keys)


def setup(c, tool=None):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    c.extras["posture"] = "reared"
    if tool:
        c.tool_side, c.tool_name = "R", tool


def tool_clip(name, N, tool_keys, grips, body_keys, ear_keys, events, tool, loop=False, twitches=(), blink_at=(), extras=None):
    """the LEAD of a crew job: the tool channel follows tool_keys; both paws ride grips (dyn z values)
    of the moving tool (R on the first, L on the second, palms on the handle's sides)."""
    B = Body()
    R = B.R
    c = Clip(name, N, loop=loop)
    setup(c, tool)
    tc = Curve(tool_keys, N if loop else None)
    c.fn("tool", tc)
    gR, gL = grips
    fr = sorted({k[0] for k in tool_keys} | {0, N})
    c.poses([(f, paws(R, along(tc(f), gR, -0.006, -0.002), along(tc(f), gL, 0.006, -0.002), hand_R=(-40, 0, 70), hand_L=(-40, 0, -70))) for f in fr])
    c.poses([(0, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    c.poses([(f, B.rear(**kw)) + ((m,) if m else ()) for f, kw, m in body_keys])
    c.lags.update({"aim.head": 1.3, "aim.neck": 0.8})
    ears(c, ear_keys)
    twitch(c, twitches)
    blinks(c, blink_at)
    c.events += events
    c.extras["crew"] = dict(partnerAt=PARTNER_AT)
    if extras:
        c.extras.update(extras)
    return c


def partner_clip(name, N, body_keys, ear_keys, events=(), loop=False, twitches=(), blink_at=()):
    """a crew PARTNER: body rhythm only (the director IKs its paws onto its grip of the moving tool)"""
    B = Body()
    R = B.R
    c = Clip(name, N, loop=loop)
    setup(c)
    p0 = reach(B, N0)
    hold = paws(R, p0 + Vector((-0.008, 0, 0)), p0 + Vector((0.008, 0, 0)))
    c.poses([(0, hold), (0, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    c.poses([(f, B.rear(**kw)) + ((m,) if m else ()) for f, kw, m in body_keys])
    c.lags.update({"aim.head": 1.6, "aim.neck": 1.0})
    ears(c, ear_keys)
    twitch(c, twitches)
    blinks(c, blink_at)
    c.events += list(events)
    return c


N0 = dict(lean=12, head=-8)     # the reared neutral (start / end of every clip)
KG = (KNIFE_GRIPS[0] + KNIFE_GRIPS[1]) * 0.5     # knife: paws' mean point on the handle
SG = (SPIDER_GRIPS[0] + SPIDER_GRIPS[1]) * 0.5   # spider: paws' mean point on the handle
CARRY = ("rel", -0.021)                          # tool end height for the neutral carry (~6 deg nose-down)


def _hz(h, d):
    """horizontal (Blender) point at heading h (deg), distance d"""
    a = math.radians(h)
    return Vector(F(math.sin(a) * d, math.cos(a) * d, 0.0))


def _flat(v, z=0.0):
    return (round(v[0], 4), round(v[1], 4), z)


def tool_keys_for(body, frames, g_end, g_paw, extra=None):
    B = Body()
    rc = reach_curve(B, body, extra)
    return grip_keys(rc, frames, g_paw, g_end), rc


# ======================================================================================= score
def clip_score_lead():
    N = 90
    H = TOOL_HEAD
    body = [(0, N0, EASE), (14, dict(lean=14, curl=-3, head=-18, dy=0.005, yaw=8, tail=dict(lift=0.2)), EASE), (20, dict(lean=30, curl=4, head=-25, dz=-0.006, yaw=8), FAST),
            (23, dict(lean=38, curl=7, head=-28, dz=-0.014, yaw=10), HIT),
            (33, dict(lean=26, curl=2, head=-24, dz=-0.004, yaw=4), None), (40, dict(lean=18, head=-14, yaw=0), EASE),
            (45, dict(lean=14, curl=-3, head=-18, dy=0.005, yaw=8, tail=dict(lift=0.2)), EASE), (50, dict(lean=30, curl=4, head=-25, dz=-0.006, yaw=10), FAST),
            (53, dict(lean=38, curl=7, head=-28, dz=-0.014, yaw=12), HIT),
            (63, dict(lean=26, curl=2, head=-24, dz=-0.004, yaw=6), None),
            (74, dict(lean=2, head=6, head_roll=26, side=9, dy=0.006, tail=dict(sway=0.5, lift=0.3)), EASE), (84, dict(lean=4, head=2, head_roll=22, side=7, tail=dict(sway=0.3)), EASE), (90, N0, EASE)]
    T = TOM_H
    fr = [(0, CARRY, H, 0, EASE), (14, T + 0.012, H, 0, EASE), (20, T + 0.003, H, 0), (23, T - 0.002, H, 0, HIT), (33, T - 0.002, H, 0),
          (40, T + 0.012, H, 0, EASE), (50, T + 0.003, H, 0), (53, T - 0.002, H, 0, HIT), (63, T - 0.002, H, 0),
          (70, T + 0.016, H, 0, EASE), (90, CARRY, H, 0, EASE)]
    tk, rc = tool_keys_for(body, fr, KNIFE_TIP, KG, {33: dict(fwd=-0.014, x=0.004), 63: dict(fwd=-0.014, x=-0.004)})   # each stroke DRAWS back along the blade
    tc = Curve(tk, None)
    top = along(tc(23), KNIFE_TIP)
    ek = [(0, (0, 0), (0, 0)), (20, (14, 4), (14, 4)), (25, (4, 0), (4, 0)), (50, (14, 4), (14, 4)), (55, (4, 0), (4, 0)), (74, (20, -4), (16, -4), FAST), (90, (0, 0), (0, 0), EASE)]
    ev = [(23, "contact", {"stroke": 1}), (53, "contact", {"stroke": 2}), (56, "scored", {})]
    c = tool_clip("score_lead", N, tk, (KNIFE_GRIPS[0], KNIFE_GRIPS[1]), body, ek, ev, "knife", twitches=(10, 45, 76), blink_at=(40, 86),
                  extras=dict(station=dict(tomato=_flat(top), toolHeading=H)))
    c.extras["scene"] = [dict(kind="tomato", at=c.extras["station"]["tomato"], states=[[0, "whole"], [56 / FPS, "scored"]])]
    return c


def clip_score_partner():
    N = 90
    body = [(0, N0, EASE), (16, dict(lean=24, curl=2, head=-20, dz=-0.004, yaw=-8), EASE), (23, dict(lean=30, curl=3, head=-24, dz=-0.007, yaw=-8), HIT),
            (36, dict(lean=20, head=-16, yaw=-4), EASE), (53, dict(lean=30, curl=3, head=-24, dz=-0.007, yaw=-10), HIT), (66, dict(lean=18, head=-12), EASE),
            (76, dict(lean=6, head=2, head_roll=-10, dy=0.004, tail=dict(sway=-0.2)), EASE), (90, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (22, (12, 2), (12, 2)), (76, (18, -4), (20, -4), FAST), (90, (0, 0), (0, 0), EASE)]
    return partner_clip("score_partner", N, body, ek, twitches=(12, 60, 80), blink_at=(44, 84))


# ======================================================================================= spider jobs
def clip_scoop_lead():
    N = 72
    H = TOOL_HEAD
    body = [(0, N0, EASE), (10, dict(lean=8, head=-12, dy=0.003), EASE), (24, dict(lean=34, curl=4, head=-26, dz=-0.008), EASE), (28, dict(lean=36, curl=4, head=-26, dz=-0.010), HIT),
            (36, dict(lean=38, curl=4, head=-24, dz=-0.010, yaw=4), FAST), (44, dict(lean=30, curl=3, head=-20, dz=-0.012), EASE),
            (52, dict(lean=-6, curl=-5, head=-2, dy=0.010, tail=dict(lift=0.5)), FAST), (58, dict(lean=-10, curl=-6, head=0, dy=0.012, tail=dict(lift=0.6, sway=0.2), feet={"L": (6, 0), "R": (6, 0)}), EASE),   # counter-lean on the load
            (66, dict(lean=4, head=-6, dy=0.005, tail=dict(lift=0.2)), EASE), (72, N0, EASE)]
    fr = [(0, CARRY, H, 0, EASE), (10, ("rel", -0.006), H, 0, EASE), (24, 0.022, H, 0), (28, 0.012, H, 0, HIT),
          (36, 0.014, H, 0, FAST), (44, 0.024, H, 0, EASE), (56, ("rel", -0.012), H, 0, FAST), (64, ("rel", -0.024), H, 0, EASE), (72, CARRY, H, 0, EASE)]
    keys, rc = tool_keys_for(body, fr, SPIDER_BASKET, SG)
    slot = along(Curve(keys, None)(36), SPIDER_SLOT[1], 0, SPIDER_SLOT[2])
    ek = [(0, (0, 0), (0, 0)), (26, (14, 4), (14, 4)), (40, (8, 0), (8, 0)), (56, (-12, 8), (-12, 8), FAST), (72, (0, 0), (0, 0), EASE)]
    c = tool_clip("scoop_lead", N, keys, (SPIDER_GRIPS[0], SPIDER_GRIPS[1]), body, ek, [(28, "contact", {}), (36, "scoop", {})], "spider", twitches=(6, 46), blink_at=(50,),
                  extras=dict(station=dict(tomato=_flat(slot), basketSlot=SPIDER_SLOT)))
    c.extras["scene"] = [dict(kind="tomato", at=c.extras["station"]["tomato"], states=[[0, "scored"]], path=[[36 / FPS, 99, "tool", SPIDER_SLOT]])]
    return c


def clip_scoop_partner():
    N = 72
    body = [(0, N0, EASE), (26, dict(lean=32, curl=3, head=-24, dz=-0.008, yaw=-6), EASE), (34, dict(lean=40, curl=4, head=-20, dz=-0.010, yaw=-10), FAST),
            (44, dict(lean=28, curl=2, head=-18, dz=-0.012), EASE), (56, dict(lean=2, curl=-3, head=-2, dy=0.006, tail=dict(lift=0.2)), FAST), (72, N0, EASE)]
    return partner_clip("scoop_partner", N, body, [(0, (0, 0), (0, 0)), (34, (16, 4), (16, 4), FAST), (56, (-10, 6), (-10, 6), FAST), (72, (0, 0), (0, 0), EASE)], twitches=(30,), blink_at=(60,))


def clip_dip_lead():
    """SOLO dip (the blancher's tin-can stand holds one rat): over the rim, into the boil, steam
    flinches, a swirl, lift and drip. The partner waits on the deck (dip_partner: reactions only)."""
    N = 180
    H = -TOOL_HEAD          # MIRRORED (tool to the rat's right): on the tin can the rat then faces so its tail
    W = POT_WATER - STEP_H  # hangs clear of the bowl stack behind the step (contact audit, SPEC 23a)          # water surface, rat-root relative (rat on the step)
    body = [(0, N0, EASE), (10, dict(lean=6, head=-6, dy=0.003), EASE), (22, dict(lean=14, head=-14), EASE), (30, dict(lean=26, curl=3, head=-24, dz=-0.004), EASE),
            (40, dict(lean=22, head=-18), None), (45, dict(lean=28, curl=4, head=-26, dz=-0.006), None), (48, dict(lean=-22, curl=-8, head=24, head_yaw=-45, yaw=-14, dy=0.016, tail=dict(lift=0.5, sway=-0.4)), FAST),   # steam! recoil
            (60, dict(lean=0, curl=-2, head=4, head_yaw=-20, yaw=-6, dy=0.006), EASE), (76, dict(lean=6, head=-4, head_yaw=-10, side=6, dy=0.004, tail=dict(sway=0.3)), EASE),
            (92, dict(lean=10, head=-14, head_yaw=4, side=-6, dy=0.003, tail=dict(sway=-0.3)), EASE),
            (105, dict(lean=14, head=-16), None), (108, dict(lean=-14, curl=-6, head=18, head_yaw=-38, yaw=-12, dy=0.012, tail=dict(lift=0.4)), FAST),   # flinch 2 (smaller)
            (120, dict(lean=2, head=0, head_yaw=-16, dy=0.005), EASE), (140, dict(lean=26, curl=3, head=-22, dz=-0.008), EASE),
            (150, dict(lean=-12, curl=-6, head=6, dy=0.012, tail=dict(lift=0.5)), FAST), (162, dict(lean=0, head=-16, dy=0.006, tail=dict(lift=0.2)), EASE), (172, dict(lean=2, head=-14, head_roll=-12, dy=0.005), EASE), (180, N0, EASE)]
    fr = [(0, CARRY, H, 0, EASE), (10, ("rel", -0.004), H, 0, EASE), (22, ("rel", -0.006), H, 0), (30, W + 0.020, H, 0), (34, W - 0.004, H, 0, FAST),
          (42, W - 0.012, H, 0, EASE), (48, W + 0.004, H, 0, FAST), (60, W - 0.010, H, 0, EASE), (76, W - 0.012, H - 6, 0, EASE), (92, W - 0.010, H + 6, 0, EASE),
          (108, W + 0.006, H, 0, FAST), (118, W - 0.010, H, 0, EASE), (132, W - 0.014, H, 0, EASE), (140, W - 0.014, H, 0, EASE),
          (150, W + 0.050, H, 0, FAST), (158, ("rel", 0.004), H, 0), (162, ("rel", 0.012), H, 0, FAST), (166, ("rel", 0.002), H, 0), (169, ("rel", 0.010), H, 0, FAST),
          (180, CARRY, H, 0, EASE)]
    curl_tail = lambda kw: dict(kw, tail=dict(kw.get("tail", {}), curl=max(kw.get("tail", {}).get("curl", 0.0), 0.9), lift=kw.get("tail", {}).get("lift", 0.0) + 0.15))
    body = [(f, curl_tail(kw), m) for f, kw, m in body]   # the step is narrow: the tail stays curled round the can (copies: N0 is shared)
    def mirror(kw):
        kw = dict(kw)
        for k_ in ("yaw", "head_yaw", "side", "head_roll"):
            if k_ in kw:
                kw[k_] = -kw[k_]
        if "tail" in kw and "sway" in kw["tail"]:
            kw["tail"] = dict(kw["tail"], sway=-kw["tail"]["sway"])
        return kw
    body = [(f, mirror(kw), m) for f, kw, m in body]
    keys, rc = tool_keys_for(body, fr, SPIDER_BASKET, SG)
    tc = Curve(keys, None)
    bk = along(tc(132), SPIDER_BASKET)
    pot_d = math.hypot(bk.x, bk.y) - 0.012      # the pot centre a touch nearer than the deepest basket point
    ek = [(0, (0, 0), (0, 0)), (30, (14, 4), (14, 4)), (48, (-30, 14), (-30, 14), FAST), (70, (-12, 6), (-12, 6), EASE), (100, (-6, 2), (-6, 2)),
          (108, (-30, 14), (-30, 14), FAST), (126, (-10, 4), (-10, 4), EASE), (162, (12, 0), (10, 0)), (180, (0, 0), (0, 0), EASE)]
    ev = [(34, "lower", {}), (48, "flinch", {}), (108, "flinch", {}), (148, "lift", {}), (162, "drip", {}), (169, "drip", {})]
    c = tool_clip("dip_lead", N, keys, (SPIDER_GRIPS[0], SPIDER_GRIPS[1]), body, ek, ev, "spider", twitches=(14, 26, 62, 130, 174), blink_at=(48, 108, 176),
                  extras=dict(station=dict(stepH=STEP_H, potDist=round(pot_d, 4), potHeading=H, basketSlot=SPIDER_SLOT, solo=True)))
    c.extras.pop("crew", None)
    c.poses([(0, {"face.blink_L": 0.0}), (46, {"face.blink_L": 0.0}), (49, {"face.blink_L": 0.85, "face.blink_R": 0.85}, FAST), (70, {"face.blink_L": 0.4, "face.blink_R": 0.4}), (140, {"face.blink_L": 0.0, "face.blink_R": 0.0})])
    c.extras["scene"] = [dict(kind="pot", at=tuple(_hz(H, pot_d) + Vector((0, 0, -STEP_H))), r=POT_R, h=POT_HT, water=POT_WATER),
                         dict(kind="can", at=(0, 0.004, -STEP_H), r=0.042, h=STEP_H), dict(kind="tomato", at=(0, 0, 0), states=[[0, "scored"], [148 / FPS, "blanched"]], path=[[0, 99, "tool", SPIDER_SLOT]])]
    c.extras.update(ground=-STEP_H, feet=0.0, zoom=0.85, focus=F(0.0, 0.05, 0.06), mirrored=True)
    return c


def clip_dip_partner():
    """the dip partner waits on the deck below the step: rises on its haunches to watch, flinches
    with the lead at each steam burst (no tool)"""
    N = 180
    body = [(0, N0, EASE), (30, dict(lean=2, head=12, dy=0.004, tail=dict(lift=0.1)), EASE), (48, dict(lean=-6, curl=-4, head=14, head_yaw=30, yaw=10, dy=0.008, tail=dict(lift=0.3, sway=0.3)), FAST),
            (64, dict(lean=2, head=10, head_yaw=18, dy=0.005), EASE), (90, dict(lean=4, head=12, side=-4, dy=0.003), EASE),
            (108, dict(lean=-6, curl=-4, head=14, head_yaw=34, yaw=12, dy=0.009, tail=dict(lift=0.35)), FAST), (124, dict(lean=4, head=10, head_yaw=12, dy=0.004), EASE),
            (150, dict(lean=-2, curl=-3, head=8, dy=0.007, tail=dict(lift=0.25)), FAST), (162, dict(lean=6, head=4), EASE), (180, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (48, (-30, 14), (-30, 14), FAST), (80, (-8, 4), (-8, 4)), (108, (-30, 14), (-30, 14), FAST), (130, (-8, 2), (-8, 2)), (180, (0, 0), (0, 0), EASE)]
    return partner_clip("dip_partner", N, body, ek, twitches=(20, 70, 134), blink_at=(48, 108, 170))


def clip_ice_lead():
    N = 120
    H = TOOL_HEAD
    Wt = ICE_WATER
    body = [(0, N0, EASE), (8, dict(lean=8, head=-8, dy=0.003), EASE), (20, dict(lean=16, head=-16), EASE), (26, dict(lean=24, curl=3, head=-22, dz=-0.004), FAST),
            (34, dict(lean=24, curl=10, head=-20, dz=-0.012, side=9.0, yaw=7.0, head_yaw=-16.0, tail=dict(curl=0.7, sway=0.3)), FAST), (36, dict(lean=24, curl=10, head=-20, dz=-0.012, side=-8.1, yaw=-6.3, head_yaw=14.4, tail=dict(curl=0.7, sway=-0.3)), None), (38, dict(lean=24, curl=10, head=-20, dz=-0.012, side=7.2, yaw=5.6, head_yaw=-12.8, tail=dict(curl=0.7, sway=0.3)), None), (40, dict(lean=24, curl=10, head=-20, dz=-0.012, side=-6.3, yaw=-4.9, head_yaw=11.2, tail=dict(curl=0.7, sway=-0.3)), None), (42, dict(lean=24, curl=10, head=-20, dz=-0.012, side=5.4, yaw=4.2, head_yaw=-9.6, tail=dict(curl=0.7, sway=0.3)), None), (44, dict(lean=24, curl=10, head=-20, dz=-0.012, side=-4.5, yaw=-3.5, head_yaw=8.0, tail=dict(curl=0.7, sway=-0.3)), None), (46, dict(lean=24, curl=10, head=-20, dz=-0.012, side=3.6, yaw=2.8, head_yaw=-6.4, tail=dict(curl=0.7, sway=0.3)), None),
            (48, dict(lean=18, curl=4, head=-14, dz=-0.005), EASE), (60, dict(lean=26, curl=3, head=-22, dz=-0.008), EASE), (68, dict(lean=0, curl=-3, head=-4, dy=0.006), FAST),
            (86, dict(lean=14, yaw=14, head=-12, head_yaw=10, tail=dict(sway=-0.3)), EASE), (94, dict(lean=18, yaw=16, head=-18, head_yaw=12, dz=-0.004), FAST),
            (104, dict(lean=14, yaw=12, head=-20, head_yaw=14), EASE), (120, N0, EASE)]
    fr = [(0, CARRY, H, 0, EASE), (8, ("rel", -0.006), H, 0, EASE), (20, ICE_RIM + 0.012, H, 0), (26, Wt - 0.006, H, 0, FAST), (32, Wt - 0.010, H, 0, EASE),
          (35, Wt - 0.010, H + 4, 0), (38, Wt - 0.010, H - 4, 0), (41, Wt - 0.010, H + 3, 0), (44, Wt - 0.010, H - 3, 0), (52, Wt - 0.010, H, 0, EASE),
          (60, Wt - 0.012, H, 0, EASE), (68, ICE_RIM + 0.016, H, 0, FAST), (80, ("rel", 0.0), H + 30, 0), (88, ("rel", -0.006), H + 45, 0),
          (94, ("rel", -0.016), H + 45, 75, FAST), (98, ("rel", -0.010), H + 45, 62), (101, ("rel", -0.016), H + 45, 70, HIT), (110, ("rel", -0.010), H + 12, 0, EASE), (120, CARRY, H, 0, EASE)]
    keys, rc = tool_keys_for(body, fr, SPIDER_BASKET, SG)
    tc = Curve(keys, None)
    bk = along(tc(44), SPIDER_BASKET)
    bowl_d = math.hypot(bk.x, bk.y) - 0.010
    ek = [(0, (0, 0), (0, 0)), (34, (-24, 12), (-24, 12), FAST), (50, (-8, 4), (-8, 4), EASE), (68, (10, 0), (10, 0)), (94, (16, -2), (18, -2), FAST), (120, (0, 0), (0, 0), EASE)]
    c = tool_clip("ice_lead", N, keys, (SPIDER_GRIPS[0], SPIDER_GRIPS[1]), body, ek, [(26, "lower", {}), (66, "lift", {}), (94, "release", {}), (101, "contact", {})], "spider",
                  twitches=(10, 56, 106), blink_at=(76, 114))
    b94 = along(tc(94), SPIDER_SLOT[1], 0, SPIDER_SLOT[2])
    tip = Vector(b94)
    tip.z = 0.0
    c.events = [e if e[1] != "release" else (94, "release", {"at": _gl(b94)}) for e in c.events]
    c.extras["station"] = dict(bowlDist=round(bowl_d, 4), bowlHeading=H, tipAt=tuple(round(v, 4) for v in tip), basketSlot=SPIDER_SLOT)
    st = c.extras["station"]
    c.extras["scene"] = [dict(kind="bowl", at=tuple(_hz(H, bowl_d)), r=ICE_R, h=ICE_RIM, water=ICE_WATER),
                         dict(kind="tomato", at=st["tipAt"], states=[[0, "blanched"]], path=[[0, 94 / FPS, "tool", SPIDER_SLOT], [94 / FPS, 100 / FPS, "fly", tuple(b94), st["tipAt"], 0.02]])]
    c.extras.update(zoom=1.0, focus=F(0.06, 0.08, 0.04))
    return c


def clip_ice_partner():
    N = 120
    body = [(0, N0, EASE), (26, dict(lean=22, curl=2, head=-20, dz=-0.004, yaw=-4), FAST), (34, dict(lean=18, curl=6, head=-14, dz=-0.006, side=-4, tail=dict(curl=0.4)), FAST),
            (37, dict(lean=18, curl=6, head=-12, dz=-0.006, side=4), None), (40, dict(lean=18, curl=6, head=-14, dz=-0.006, side=-4), None), (43, dict(lean=18, curl=6, head=-12, dz=-0.006, side=3), None),
            (52, dict(lean=16, head=-12), EASE), (68, dict(lean=0, curl=-3, head=-4, dy=0.006), FAST), (90, dict(lean=14, yaw=20, head=-14), EASE), (120, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (34, (-24, 12), (-24, 12), FAST), (50, (-8, 4), (-8, 4), EASE), (94, (14, 0), (14, 0)), (120, (0, 0), (0, 0), EASE)]
    return partner_clip("ice_partner", N, body, ek, twitches=(12, 60, 100), blink_at=(80,))


# ======================================================================================= peel
def clip_peel_tug():
    """grab the loosened skin, heave back (paws locked toward the tomato), it tears free (f46):
    the rat lands on its rump with the feet up, squashes, sits dazed, rolls over and pushes up"""
    B = Body()
    R = B.R
    N = 120
    c = Clip("peel_tug", N, loop=False)
    setup(c)
    up = lambda rx, lift: {"L": (rx, 14, lift), "R": (rx - 4, 12, lift)}
    K = [(0, N0, EASE), (12, dict(lean=40, curl=4, head=-30, dz=-0.008, dy=-0.004), EASE), (18, dict(lean=42, curl=4, head=-30, dz=-0.009, dy=-0.004), None),
         (26, dict(lean=6, curl=-5, head=-12, dy=0.006, dz=-0.006, tail=dict(lift=0.3), feet={"L": (0, 8), "R": (0, 8)}), EASE),   # heave back
         (30, dict(lean=16, curl=0, head=-18, dy=0.003, dz=-0.007), FAST), (38, dict(lean=-2, curl=-6, head=-8, dy=0.008, dz=-0.006, tail=dict(lift=0.4)), None),
         (42, dict(lean=12, head=-16, dy=0.005, dz=-0.007), FAST),
         (46, dict(lean=-20, curl=-7, head=14, dy=0.018, dz=-0.004, tail=dict(lift=0.8, curl=0.4), feet=up(-24, 0.008)), FAST),   # it tears free
         (52, dict(lean=-31, curl=-9, head=20, dy=0.026, dz=-0.004, tail=dict(lift=1.0, sway=0.4), feet=up(-46, 0.024)), FAST),   # on the rump, feet up
         (56, dict(lean=-27, curl=-6, head=12, dy=0.026, dz=-0.008, tail=dict(lift=0.8, sway=-0.2), feet=up(-40, 0.016)), EASE),   # squash
         (64, dict(lean=-25, curl=-6, head=14, head_roll=18, dy=0.025, dz=-0.004, tail=dict(sway=0.3, lift=0.6), feet=up(-32, 0.012)), EASE),   # dazed
         (76, dict(lean=-24, curl=-6, head=12, head_roll=-16, dy=0.025, dz=-0.004, tail=dict(sway=-0.3, lift=0.6), feet=up(-30, 0.010)), EASE),
         (88, dict(lean=-8, side=14, yaw=20, curl=-2, head=-4, dy=0.016, dz=-0.012, tail=dict(sway=0.5, lift=0.4), feet={"L": (-10, 6, 0.004), "R": (-6, 4, 0.0)}), EASE),   # rolls to a hip
         (98, dict(lean=22, curl=6, side=6, head=-14, dy=0.006, dz=-0.008), EASE),   # pushes up
         (106, dict(lean=6, side=-8, head=-2, head_roll=14, tail=dict(sway=-0.4)), FAST), (112, dict(lean=10, side=6, head_roll=-10, tail=dict(sway=0.3)), FAST),   # shake it off
         (120, N0, EASE)]
    top = reach(B, K[2][1], dz=-0.008)
    top.z = max(top.z, TOM_H + 0.002)
    tom = Vector((top.x, top.y - 0.016, 0.0))         # tomato centre past the paws: they pinch its near shoulder
    pk = []
    for f, kw, m in K:
        if f in (12, 18):
            p = top + Vector((0, 0, 0.003 if f == 12 else 0.0))
            hr, hl = (-80, 0, 60), (-80, 0, -60)
        elif f < 46:
            p = reach(B, kw, fwd=0.030, dz=-0.004)       # locked on the skin: arms straight toward the tomato
            hr, hl = (-70, 0, 60), (-70, 0, -70)
        else:
            p = reach(B, kw, fwd=-0.004, dz=0.010 if f < 88 else 0.0)
            hr, hl = (-40, 0, 70), (-40, 0, -70)
        pk.append((f, paws(R, p + Vector((-0.004, 0, 0)), p + Vector((0.004, 0, 0)), hand_R=hr, hand_L=hl)) + ((m,) if m else ()))
    c.poses(pk)
    c.poses([(0, {"curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45)}), (14, {"curl.L": (10, 10, 15, 20), "curl.R": (10, 10, 15, 20)}), (18, {"curl.L": (70, 75, 80, 85), "curl.R": (70, 75, 80, 85)}, FAST),
             (88, {"curl.L": (70, 75, 80, 85), "curl.R": (20, 20, 25, 30)}), (98, {"curl.L": (10, 10, 10, 15), "curl.R": (10, 10, 10, 15)}), (120, {"curl.L": (55, 60, 65, 70), "curl.R": (55, 60, 65, 70)})])
    c.poses([(f, B.rear(**kw)) + ((m,) if m else ()) for f, kw, m in K])
    c.lags.update({"aim.head": 1.5, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (12, (14, 4), (14, 4)), (26, (-12, 8), (-12, 8)), (46, (24, -6), (24, -6), FAST), (52, (-20, 10), (-24, 12), FAST), (64, (10, -8), (-6, 4)),
             (76, (-6, 4), (12, -8)), (98, (6, 0), (6, 0)), (106, (18, -6), (-14, 6), FAST), (112, (-14, 6), (16, -6), FAST), (120, (0, 0), (0, 0), EASE)])
    twitch(c, [8, 70, 100])
    blinks(c, [46, 80, 116])
    c.poses([(0, {"face.blink_L": 0.0}), (56, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (60, {"face.blink_L": 0.6, "face.blink_R": 0.3}), (84, {"face.blink_L": 0.5, "face.blink_R": 0.4}), (94, {"face.blink_L": 0.0, "face.blink_R": 0.0})])
    c.poses([(0, {"face.mouth_open": 0.0}), (24, {"face.mouth_open": 0.4}), (44, {"face.mouth_open": 0.1}), (48, {"face.mouth_open": 0.5}, FAST), (60, {"face.mouth_open": 0.2}), (90, {"face.mouth_open": 0.0}, EASE)])
    rel = reach(B, K[9][1], fwd=-0.004, dz=0.010)
    c.events += [(18, "grab", {"hands": "LR"}), (46, "peel", {}), (54, "release", {"at": _gl(rel)})]
    c.extras["station"] = dict(tomato=_flat(tom))
    c.extras["scene"] = [dict(kind="tomato", at=_flat(tom), states=[[0, "blanched"], [46 / FPS, "peeled"]])]
    return c


# ======================================================================================= wedge
def clip_wedge_lead():
    """press-chop: the knife is lifted level above the tomato (paws high, body tall), then the whole
    weight drops onto it (the partner bears down on the spine), with two small rocks at the bottom.
    Three cuts, then the blade is laid flat and the wedges are swept aside."""
    N = 150
    H = TOOL_HEAD
    BT = BOARD_T
    TOP = BT + 2 * TOM_R + 0.004                 # tomato top on the board, plus clearance
    body = [(0, N0, EASE)]
    fr = [(0, CARRY, H, 0, EASE)]
    ex = {}
    cuts = (18, 48, 78)
    for i, f in enumerate(cuts):
        body += [(f - 8, dict(lean=4, curl=-3, head=-12, dy=0.004, tail=dict(lift=0.2)), EASE), (f - 3, dict(lean=-4, curl=-6, head=-12, dy=0.008, tail=dict(lift=0.45)), EASE),
                 (f, dict(lean=38, curl=8, head=-26, dz=-0.017, yaw=6), HIT), (f + 6, dict(lean=32, curl=5, head=-22, dz=-0.012, yaw=6), EASE),
                 (f + 12, dict(lean=33, curl=4, head=-24, dz=-0.010, yaw=6), FAST), (f + 18, dict(lean=22, head=-16, dz=-0.004), EASE)]
        ex.update({f - 8: dict(dz=0.044, fwd=0.018), f - 3: dict(dz=0.050, fwd=0.022), f + 6: dict(dz=0.014)})
        fr += [(f - 8, TOP + 0.004, H, 0, EASE), (f - 3, TOP + 0.010, H, 0, EASE), (f, BT + 0.002, H, 0, HIT), (f + 6, BT + 0.002, H, 0, EASE),
               (f + 12, BT + 0.001, H, 0, FAST), (f + 18, BT + 0.006, H, 0, EASE)]
    body += [(106, dict(lean=18, head=-16), EASE), (118, dict(lean=30, yaw=-14, side=-6, head=-18, dz=-0.008), HIT), (130, dict(lean=32, yaw=16, side=6, head=-20, dz=-0.008, tail=dict(sway=0.3)), EASE),
             (140, dict(lean=8, head=-4, head_roll=8), EASE), (150, N0, EASE)]
    ex.update({118: dict(x=0.010), 130: dict(x=-0.012)})
    fr += [(106, BT + 0.012, H - 8, 70, EASE), (112, BT + 0.006, H - 10, 90, EASE), (118, BT + 0.004, H - 10, 90, HIT), (130, BT + 0.004, H + 12, 90, EASE),
           (140, ("rel", -0.010), H, 0, EASE), (150, CARRY, H, 0, EASE)]
    tk, rc = tool_keys_for(body, fr, KNIFE_TIP, KG, ex)
    tc = Curve(tk, None)
    G18, T18 = along(tc(18), KG), along(tc(18), KNIFE_TIP)
    tom = G18.lerp(T18, 0.55)                    # the tomato sits under the blade's middle at the first cut
    tom = Vector((tom.x, tom.y, BT))
    slide = tom + Vector((0.050, 0, 0))
    ek = [(0, (0, 0), (0, 0))] + [(c0 + d, a, a) for c0 in cuts for d, a in ((-4, (-10, 6)), (0, (20, -4)), (8, (4, 0)))] + [(130, (10, 0), (10, 0)), (150, (0, 0), (0, 0), EASE)]
    ev = [(fc, "contact", {}) for fc in cuts] + [(fc, f"cut{i + 1}", {}) for i, fc in enumerate(cuts)] + [(118, "slide", {"dur": 0.4})]
    c = tool_clip("wedge_lead", N, tk, (KNIFE_GRIPS[0], KNIFE_GRIPS[1]), body, ek, sorted(ev, key=lambda e: e[0]), "knife", twitches=(6, 44, 104, 136), blink_at=(30, 90, 144),
                  extras=dict(station=dict(tomato=_flat(tom, BT), board=BT, slideTo=_flat(slide, BT))))
    st = c.extras["station"]
    c.extras["scene"] = [dict(kind="board", at=(st["tomato"][0], st["tomato"][1] - 0.06, 0)),
                         dict(kind="tomato", at=st["tomato"], states=[[0, "peeled"], [18 / FPS, "halved"], [48 / FPS, "quartered"], [78 / FPS, "wedges"]], path=[[118 / FPS, 130 / FPS, "fly", st["tomato"], st["slideTo"], 0.0], [130 / FPS, 99, "at", st["slideTo"]]])]
    return c


def clip_wedge_rock():
    """the partner at the knife spine: rises with the lift, then drops its weight onto the spine"""
    N = 150
    body = [(0, N0, EASE)]
    for f in (18, 48, 78):
        body += [(f - 8, dict(lean=6, curl=-3, head=-6, dy=0.004), EASE), (f - 3, dict(lean=2, curl=-4, head=-4, dy=0.006, feet={"L": (8, 0), "R": (8, 0)}), EASE),
                 (f, dict(lean=40, curl=5, head=-26, dz=-0.012, yaw=-6), HIT), (f + 6, dict(lean=32, curl=3, head=-20, dz=-0.008), EASE),
                 (f + 12, dict(lean=38, curl=4, head=-24, dz=-0.011), FAST), (f + 18, dict(lean=22, head=-14, dz=-0.004), EASE)]
    body += [(106, dict(lean=16, head=-14), EASE), (118, dict(lean=30, yaw=-14, head=-18, dz=-0.008), HIT), (130, dict(lean=32, yaw=16, head=-20, dz=-0.008), EASE), (150, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (18, (18, -4), (18, -4), FAST), (48, (18, -4), (18, -4), FAST), (78, (18, -4), (18, -4), FAST), (100, (4, 0), (4, 0)), (150, (0, 0), (0, 0), EASE)]
    return partner_clip("wedge_rock", N, body, ek, twitches=(8, 60, 110), blink_at=(34, 94, 146))


CLIPS = [clip_score_lead, clip_score_partner, clip_scoop_lead, clip_scoop_partner, clip_dip_lead, clip_dip_partner,
         clip_ice_lead, clip_ice_partner, clip_peel_tug, clip_wedge_lead, clip_wedge_rock]
