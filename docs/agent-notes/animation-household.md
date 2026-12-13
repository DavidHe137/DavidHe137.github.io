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
