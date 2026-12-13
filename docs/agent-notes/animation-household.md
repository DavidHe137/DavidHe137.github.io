# Animation · household unit — agent notes (§22)

Clips in `tools/blender/anim_clips_household.py`; data in `content/scene/animation/household.json`;
review pages `tools/web/anim_household_sheet.html` (contact sheet that draws the clip's
`meta.station`) and `tools/web/anim_household_map.html` (top-down/front ortho map of kitchen+props
with labelled places; `?x=a,b&z=c,d&propsglb=...`).

## Roadblocks → workarounds
- **`tools/web/anim_sheet.html` is stale**: it calls `D.makeStandIns()`, which director.js no longer
  exports → the page never sets `__ready`. → The household sheet uses `D.standIn(type)` via a Proxy.
- **`rat.js` fur crashes on this branch's rat.glb** (`createFurShells`: no `uv`/`furlen` attribute) →
  review on the bare mesh (`model=` without `ratjs=`).
- **Tiny arms vs. a big head.** Shoulder (0.0165, 0.002, 0.095), wrist reach 0.038 + ~0.008 to the prop
  bone. Anything a rat works on must sit at ~0.05–0.10 m height within ~0.045 m in front of the body,
  i.e. right under the muzzle. Deep leans to reach lower drive the snout into the prop (first scrub put
  the head in the bowl). → Work zone ≤ rim height only where reachable; keep the head pitched up
  (neck −8, head −16) and let the eyes look down. Constants at the top of the module.
- **Two-handed grabs in front of the face collide with the snout** (door edge). → door_pull became a
  tandem heave on a pull-cord tied to the fridge handle (also cuter world-building).
- **Head-carry can't be hand-supported**: hands top out at ~0.133 m, head top ~0.17. tip_bin is a
  near-rim lift that rotates the bowl about the counter edge (reachable to ~40° tilt), not a head tip.
- **Plan-view curl on a pitched trunk:** with hips pitched forward ~68° (lying), a z-turn on the spine is
  a roll about the trunk axis (head looked sideways); use the side-bend (+y). The hips pitch also lifts
  the tail; cancel it in the tail base pitch (`SLEEP_TAIL[0] = −58`).
- **Fragment-only tasks compile after all base tasks** (they're appended), so a fragment task with
  `at: 0` for a rat that also has later base tasks runs after them (the nap ran at 1172 s). → put such
  behaviour in the roster idle (lead request) or in a replaced base task.
- **The recipe overruns the cycle**: base clean ended 695 s > 660; with the household tasks restock ends
  ~722 s. Lead asked to re-budget the cycle (~780 s).
- **Counter clutter vs. the meal ring:** prop_mug (0.13,−0.33) and prop_egg_bowl (0.42,−0.25) sit inside
  the ring around `eat_center` (0.30,−0.21); bread blocks base `sink_edge`; base `towel_bed` fallback is
  inside prop_compost → napper bed moved to `hh_towel_bed` (−0.25,−0.56).

## Techniques that worked
- Station geometry written to clip meta (`station: {kind: bowl|rope|glass|towel|cord|crumbs|load}`) so
  the sheet draws the right scenery with no per-clip page code.
- Analytic channels (`c.fn`) driven by an eased *phase* curve for circles (scrub) — speed varies without
  the corner hesitations of keyed circles.
- Tool frames for non-tools (compost bowl) via `tool_from_dir(o, up, fwd)`: holder +Y = up, +Z = fwd.
- Mirrored pair variants via a parameter (`tip_clip(name, s)`, `door_clip(name, back)`).

## Tuned values (current)
WASH_D 0.103 (near rim 4 cm ahead clears the belly); EAT_D 0.11, EAT_B_D 0.125; ROPE_EDGE 0.15;
GLASS 0.069; TIP: R 0.087, H 0.065, GAP 0.08, IN 0.02, NEAR 0.026, MAX 38°; DOOR_CORD 0.30 / H 0.11.

## Critic prompt (round 1, useful)
Blind, sheets only + SPEC §1–4/§18 + one-line intent per clip; scores W/C/T/A; flaws with frame, view,
fix; "be strict, no praise"; list of interpenetration/floating/dead-hold/symmetry checks. Round 1 (3
critics) scored everything 2–6. Consistent notes: arms-only acting (lock-still trunk), cord drawn
through bodies (sheet routing of the slack), `_b` partners are clones (need own timing/mechanics), no
visible counter-lean on loads, sleep reads as a face-down crawl, eat variants share one sit pose,
hands not on the tip_bin rim, snout through glass on lookout.

## Round 2 changes (after critics round 1)
- Rope/door: the "lean" was there in the data (~20° hips→head) but the forward-flexed big head hid it.
  → trunk as a straight board at 40° (+6 anchor, +4 haul), neck/head only +4..+10, feet far forward;
  measured hips→head lean ≈ 32° with `/tmp`-style check (solve_frame + print P[bone]) — do that
  numeric check before rendering, it is 10× faster than a sheet.
- Sheet rope/cord slack now leaves the rear fist past the right hip to the floor (critics read the
  old straight-back slack as "the cord goes through the body"). The anchor's twine is drawn level
  from the front rat's fists (ROPE_H_B).
- Sleep is side-lying (hips roll +78°, spine flex = C-curl in the ground plane), IK feet tucked.
  Known gap: the runtime verlet tail drapes straight regardless of the clip's curl.
- `_b` partners get their own mechanics: door_pull_b plops on its rump at the pop; tip_bin_b reacts 3
  frames late and squats deeper; rope anchor has a level waist-height twine and deeper lean.
- eat variants now differ in the sit: eat = haunches (knees up), eat_b = side-saddle, eat_c = legs
  out, leaning back on one paw for the belly pat; no clip puts the face in the bowl.

## §20b pivot (rats are quadrupeds) — household rewrite
- All upright clips were replaced. The module now builds every clip as a per-frame pose function
  (`drive(c, fn)`, memoised per frame) on top of the lead's `anim_clips_quad.reared_keys` /
  `fours_keys` / `reared_aims` / `fours_aims`, with absolute `aim.<bone>` posture and
  `handaim.<s>` paw directions. All geometry comes from `L.CURRENT_REST` (rig v2: shoulder 0.033,
  hip 0.040, eye 0.056, reared paws ~0.085 high about 3 cm in front of the chest).
- Bake with `--rig assets/build/ext/rat_v2.glb --units quad,household` (my clips import
  anim_clips_quad, so the quad unit must be in the build). 18 clips bake in ~45 s.
- Reared: eat, eat_b, eat_c, dry, lookout, rope_lower/haul(+_b). Fours: scrub (inside the bowl,
  sponge under the front paws), sweep and tip_bin (shove gaits with rootSpeed, for the director's
  `push` step), door_pull(+_b)/door_hold(+_b) (cord in the teeth, scrabbling back; meta.doorOpen is
  [[t, rad]] for the `drive` step), sleep (C-curl via yawed spine aims in the ground plane), wake.
- The sheet page reads `[[t, rad]]` doorOpen, draws `tub` (washer in the bowl), `pushload`, and puts
  the cord end at the jaw for the mouth-pull clips.
- Fragment v2: ropes (sugar twine from the jar's socket_rope_anchor over hh_rope_edge, and the fridge
  cord from socket_fridge_handle_low_l), push steps (brush, compost), drive on fridge_door_l, move
  {arc:0} for the jar, staggered gather (wait 0.35·(i mod 8) s), 22 seats around eat_center (8 inner
  at 0.105 from the nearest bowl, 14 outer on an ellipse rx 0.37 rz 0.20, the front-edge seats
  dropped), and wash/clean/restock as parallel tasks after eat. Loop ends ~475 s (cycle 720).
- Front-row tails hung over the counter edge with eat_center at z −0.20 → moved to z −0.27.

## Quad round 1 critics → fixes (rig v2.1)
- Measure before staging (geo check: solve_frame + posed_points). v2.1 reared: chest ~1.5 cm BEHIND the
  root, paws ~1 cm ahead at z 0.083, nose 2.2 cm ahead at z 0.105. Fours: nose 7.3 cm ahead, z 0.044.
  → lookout GLASS 0.03 (was 0.05: paws never reached), tip_bin bowl placed from the measured nose at
  the shove frame (meta.pushDist), scrub restaged reared over the rim (the rat is longer than the bowl).
- **rig.js foot planting broke the reared tiptoe lookout** (feet lock on contact, then the body pulled
  apart from f180): `off=feet` in the sheet proved it. → `noPlant` on every reared station clip (the
  feet never step). Reported to the lead.
- Negative `dz` on fours clips laid the belly on the counter (legs buried) → keep dz ≥ 0 on fours.
- Rope "teddy-bear sit": hips dropped and the reared_aims lean summed to ~vertical → hips up, lean0 −28/−32.
- Ears turned edge-on read as fins → ear turn clamped to ±5°.
- Sheet: pushload station is in Blender coords (y negative = ahead), like the other stations.

## Timing pass (720 s cycle)
- Meal is 25 s. Crew rats (washer, dryer, sweeper, porters, chopper, whisker, blancher) eat 5–12 s inside their own cleanup tasks (after: gather), so cleanup overlaps the meal tail.
- Wash and dry run 1 loop each. Director run: gather 529, eat 554, restock 565, restock_b 563, clean 572, wash 596.
- Wash is held up by two-rat carry_walk at ~0.1 m/s: plates (x 1.77) → sink (x −1.28) is 18 s, and the return is 31 s. A `speed` option on carry steps (not in director.js yet; requested from the lead) would bring it to ~575.
- Debug trick: copy tools/shoot.mjs to a temp file with `page.evaluate(process.env.EVAL)` and dump `__director.schedule.segments[rat]` / `.objects[obj]` to see per-step times.

## Quad round 2 critics → fixes (rig v2.3)
Round 2 (3 critics, 17 sheets): 3–7, nothing at 8. The worst were tip_bin, scrub, the rope family, wake, sleep and door_pull. Fixes:
- **rope**: `reared(pelvis=…)` now tips the pelvis back too (`aim.hips`), so the whole body leans 30–50° behind the feet. Before, only the spine bent and the rat still read upright. Haul is an explosive heave, a strain hold with tremor, a smaller second pull and a step back. Lower is braced far back with a slip, a catch and a hand-over-hand re-grip. The _b anchor uses the same curves sampled 4 frames late, sits lower and plants its feet wider.
- **tip_bin**: its own clip (TIP_N 36, TIP_STRIDE 0.06). Load, heave (the root advances 85% of the stride in 7 frames), strain hold with tremor, recoil, hind-foot re-plant. The head is turned aside (TIP_HEAD_YAW) so the cheek and shoulder take the wall under the flared rim. The bowl is placed from the posed head/shoulder points against the lathe profile (`compost_wall`) with 2 mm skin. `meta.loadPush` [[t, m]] (bowl lead over steady root motion) and `meta.loadRock` [[t, rad]] (tip away) are drawn by my sheet. The director could drive them; not requested yet.
- **scrub**: real sizes. The noodle bowl is r 7.65 cm, h 6.5 cm; the props sponge is 9×6×~2.7 cm. The washer rears on tiptoe with its belly on the rim and shoves the sponge end-first into the bowl, tilted 42° down, paws on its top end (SCRUB_TOP). Power strokes are 3 frames in and 9 back; then a peek, a stubborn-spot burst and a sniff. SCRUB_D 0.118.
  - Lesson: arm IK fell ~1.3 cm short of the earlier wall targets. Check reach with `solve_frame` (scratch chk2.py) before trusting a sheet.
  - Lesson: the tool frame convention is tool_from_dir(pos, d = stand-in long axis (+Z, toward the working end), hint = stand-in top (+Y)). Verified numerically in the sheet (`window.__dbg.tool()`).
- **fragment**: new place hh_washer (bowl − 0.118 x). The washer used to walk to the bowl centre. hh_dryer offset 0.112 (DRY_D for the real bowl).
- **BOWL_R/BOWL_H** are now the real noodle bowl (0.0765 / 0.065) for the eat, dry and scrub stations.
- **sleep**: a tighter C curl (SLEEP_YAWS, head yaw 172). `aim.tail_01` is overridden (SLEEP_TAIL_DIR) so the tail runs forward along the flank and wraps round the front. The fours `aim.tail_01` used to pin it straight back, cancelling the tail channel. Breathing is doubled.
- **wake**: 7 s. Sleepy beat, groggy head lift, uncurl, front stretch (chest low, rump high, held), hind-leg stretch, a held yawn (jaw 24°), wet-dog shake, blink, sniff, look left and right.
- **door_pull**: the body travels back DOOR_TRAVEL (3 cm) in heaves with the feet skidding. a sits down hard on its rump with the front paws up; b tips onto its side. Both get a two-step scramble and keep the head level (pitch ≤ ~25°, no big roll). `meta.cordTension` [[t, 0..1]]. door_hold starts at DOOR_TRAVEL, raked back, with a door-gains surge, a 3 mm slide, a foot re-plant, a jaw re-grip with a head shake and a glance.
- **eat**: nibble bursts, a swallow with a chin dip, breathing, weight shift, an ear-led glance with a late chest, and a rise before the dip. **eat_c** is distinct: hunched with elbows out, choppy chew, a real 16 mm airborne hop, two different licks, a blissful lean back.
- **lookout**: the glass is measured from the posed nose (−3 mm, two-pass drive). New beats: nose bump, ear perk, weight shift, tail drift. The paws are flat on the pane but can't reach above chin height on this rig (arm reach ~3.1 cm).
- **sweep**: a low bulldoze (shoulders down, rump up), paws pressed on the handle with elbows bent, the tail dragging.
- **Timing after the fixes**: gather 530, eat 556, restock 567, restock_b 565, clean 580, wash 598 (waiting on the carry `speed` request).

## Round 3 critics → fixes (rig v0.5, props 9ea0d0e)
Round 3: 3–6. The consensus was that clips were too static at 10–12 samples (accents shorter than the sample spacing are invisible), the loops too short for multi-beat briefs, the variants clones, and the gizmos noisy. Fixes:
- Sheets for critics now use `&trail=none`. Make every acting beat last ≥ 6 frames and give it a silhouette change, or it doesn't exist at critic sampling.
- **rope**: ROPE_N 96 (3.2 s). Haul: coil, heave, trembling hold, hand-over-hand, step back, then a slipping heave and re-grip. Lower: hand-over-hand pay-out with paws alternating, a slip (paws dragged out, body lurches) with an overshooting catch, a step forward, then a second slip. _b: ROPE_B_DELAY 6 f, side-on (ROPE_B_TWIST 32°), cord over the right shoulder, lower, wider feet, 0.75 amplitude. Fragment loops 10 → 5; the jar move triggers on 'slip'.
- **lookout**: v0.5 arm reach (~0.046) lets the paws sit on the pane flanking the face (LOOK_PAW_X/Z 0.024/0.118). The settle drops to 0.15 tall, the light-follow is ±38°, and the wipe is a big arc kept within reach.
- **scrub**: SCRUB_TOP (−0.060, 0.074) and SCRUB_STROKE 0.025 along the sponge axis. The head stays up and to the side (pitch −14, yaw 18), so the face is clear of the sponge. Stroke frames lean +18° with dy −0.012 so the paws keep reach (verified with chk2: hands hit their targets).
- **door_pull**: on the pop the pose blends (`Q._mix`) to a reared sit (lean −6, paws up at z 0.09), which reads as a hard rump sit. b is offset 8 f, scrabbles with period 7, and plants wider.
- **door_hold**: raked back (dy T+0.018) with the forelegs planted forward and skidding on the 1.2 cm surge. Bigger tremor, a head yank and an 18° jaw on the re-grip.
- **tip_bin**: TIP_N 60 (2 s), TIP_STRIDE 0.08. The tilt is held through the strain. TIP_SKIN is 0.011: the near rim rises toward the head when the bowl tips away, so the clearance must cover the rock. loadPush/loadRock are sampled every frame.
- **sweep**: SHOVE_N 48 with two pushes and two hind steps per cycle; SHOVE_STRIDE 0.11.
- **wake**: 8 s (N 240). Uncurl 60→100, the rest shifted 30 f, a bigger hind stretch.
- **sleep**: on v0.5 the tail curl sign flipped (the curl was going up). SLEEP_TAIL (0,0,0,120,0,50) with SLEEP_TAIL_DIR z −0.12 wraps the tail round the front (checked with chk3: the tail tip sits ahead of the body at floor level). The kick is bigger.
- **Fragment**:
  - Wash ends with the bowl in hh_dish_rack (socket_dish_rack), saving the 30 s return. bowl_1 pops home at the wrap (flagged to the lead).
  - hh_napper_bed → socket_napper_bed.
  - Carry speed 1.5–1.8 (lead's new option; quad pairs carry on their backs).
- **Timing (director here)**: eat 468; restock 477, restock_b 475, wash 477, clean 491.

## Contact audit (SPEC §23a) and round 4 → fixes
- **Audit script**: the full source is at the end of this file (Appendix A).
  - Run: `blender -b --factory-startup -P <audit.py> -- clip…`. It bakes each clip onto rat_v2.glb, evaluates the skinned mesh every 2 frames and reports the worst penetration per prop, with the frame and the dominant bone.
  - Props checked: floor; noodle-bowl wall material (3 mm) plus trunk/upper arm inside the bowl below the rim; compost bowl with loadPush/loadRock applied; glass plane; sponge box (tool frame).
  - Tail vertices are excluded from the floor check because the runtime tail verlet collides with surfaces. Whiskers are excluded everywhere.
  - Result after tuning: every clip ≤ 3 mm, and that is resting contact only (paws on a rim, fingers on the counter).
- Audited fixes:
  - ROPE_DZ 0.012: the tipped-back pelvis sank the rump 11–17 mm into the counter.
  - door sit dz +0.002.
  - SLEEP_DZ +0.002 and sleep paws z 0.010.
  - TIP_SKINS: per-bone mesh radii (head 16 mm, neck 18 mm, shoulders 14 mm, chest 22 mm) plus TIP_SKIN 9 mm.
  - LOOK_NOSE_CLEAR 0.016: the nose mesh tip sits ~1 cm ahead of the nose bone head.
  - scrub:
    - SCRUB_D 0.133 (hh_washer offset matches), so the shoulders stay outside the rim.
    - SCRUB_TOP (−0.050, 0.072), SCRUB_STROKE 0.016 and SCRUB_PAW_UP 0.021: the paws rest on the sponge's top face and stay within reach.
    - The head is turned 30° aside and the sniff no longer dips the head into the sponge.
  - eat/eat_c: smaller dip and lean-in, so the head clears the rim.
  - dry: lean 30, wad 1.6 cm above the rim.
- Rope `_b` is truly side-on now: the fragment's hh_rope_face_b turns the anchor ~35° and the clip twists its chest back to the twine. Its fists moved out to the shoulder, clear of the cheek.
- door_pull_b keeps its head turned aside (+22°) through the pull. door_pull's sit flings the paws up and out (±3.2 cm), away from the mouth.
- Director: zero warnings from my fragment. The stale kitchen.glb lacked socket_fridge_handle_low_l; re-fetch the environment GLB when sockets look missing.

## Round 5 → fixes (lead audit 5c30e4c)
- Run the lead audit with `node tools/web/anim_audit.mjs --step 3 --json out.json --anims /assets/build/anim_qh.glb`, then filter rows to my rats. A local quad+household build adds noise from other units' missing clips.
- tip_bin: the turned snout poked over the rim into the bowl (geometrically legal, but it reads as the head inside). TIP_HEAD_YAW 46 and head pitch −44 keep the snout below the rim, cheek along the wall.
- sleep: a loaf curl (SLEEP_DZ −0.015, head level, ears −40) with the tail laid back along the towel (SLEEP_TAIL_DIR backward, gentle curve). Critics read the forward-wrapped tail as a broken hind leg. A positive SLEEP_DZ gave a rump-up "prayer hunch".
- Sheet: a noodle tube (bowl → paws → mouth) for eat clips, because without it eat_b read as miming. The rope slack leaves the rear fist sideways (it used to cut through a leaning-back belly and read as the twine stabbing the torso).
- dry inspect: the wad is held at chest height, 5 cm out, instead of on the snout.
- Fragment:
  - t=0 hh_sweeper_rest (the sweeper used to idle inside prop_pot's box);
  - eat_sweeper moved off a raised object;
  - the wash pair drops at hh_rack_front, then `move`s bowl_1 into the rack;
  - all crews walk home at the end of their task.
- Open (lead-side): pair routing through props, the tail verlet using counter height on the shelf, routing past moved objects. Requested a small sponge piece for scrub.

## Round 6 → fixes: the sheet was lying
- **Big one**: with `rig=1` the sheet re-placed only the tool after the rig step. The compost bowl push/rock and the noodle were never updated in rendered frames. That is why every critic round said "the tip_bin bowl never moves" and "the noodle stays at the bowl". Fixed: `placeTool + placeLoad + placeNoodle` after `stepRigTo`. The bowl rides `root.position.z` (rig mode uses dist(warmOff + t)). Render tip_bin with `&travel=1`.
- **tip_bin**: the body now surges with the bowl (`surge` = the in-clip lead over the steady root motion, applied to hips dy and the hind feet). The cheek stays on the wall through the 4 cm lurch. The bowl is placed with `+surge(fr)`. Rock peaks at 0.24 rad. It is safe because the near rim moves away from the rat when the bowl tips away.
- **Sheet**:
  - The mouth cord ends at the jaw (the slack tail used to read as the cord ending at the flung-up paws).
  - The anchor's twine runs fists → right shoulder → down its back.
  - The door/handle proxies are translucent, so they no longer hide the face in the front view.
  - The noodle hangs from the paws forward and down to the rim (it used to rise behind the arms and vanish).
- **Clips**:
  - rope fists stop about 2.5 cm ahead of the sternum on the pull, with bigger pay-out reaches;
  - door_pull sits harder (lean −22) with the paws flung to ±4 cm at z 0.118;
  - door_pull_b loses the foot tuck that folded the hind leg;
  - the sleep tail curls tighter.
- Still capped: scrub. The props sponge (9×6 cm) can't fit inside the noodle bowl within reach; a small sponge piece is requested from the lead.

## Round 7 → fixes
- Round 7 scores were 4–7. eat, eat_c, dry, sleep and wake reached 7 from one critic.
- **Sheet**: three's `setFromPoints` on an existing BufferGeometry writes into the old buffer without resizing it. The cord line was created with 3 points, so a stale vertex at the origin drew a cord from the jaw through the belly to the floor, and the anchor's 6-point shoulder routing was cut to 3 points. Lines now use a fixed 8-point buffer padded with the last point (`setLine`). The cord sags with `meta.cordTension`.
- **dry**:
  - DRY_D 0.125 (hh_dryer offset matches) and DRY_SWEEP 8°: the wad brushed the cheek, and the far paw couldn't reach across the body.
  - The shoulder twist was the wrong sign; `twist=+8u` lets both paws reach the wad (verified with the chk6 reach check).
  - The elbows point forward.
- **rope**: the fists sit 1 cm lower (critics read forearms on the muzzle line as a trunk, and the anchor's fists as inside the face).
- **eat_b**: the fists are together and the lift goes 2.6 cm higher, so the strand reads as carried.

## Appendix A: contact audit script
```python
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
```
